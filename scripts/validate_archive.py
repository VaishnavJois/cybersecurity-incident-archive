#!/usr/bin/env python3
"""Validate the exported incident data and its derived subsets."""

from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REQUIRED_FIELDS = {
    "id",
    "organisation",
    "summary",
    "category",
    "status",
    "scale",
    "country",
    "major",
    "indiaRelated",
    "indiaReason",
    "reportedAt",
    "reportedHasTime",
    "breachDate",
    "sourceHandle",
    "sourceProfileUrl",
    "sourcePostUrl",
    "referenceUrl",
    "alsoReportedBy",
    "archivedAt",
    "updatedAt",
}
CATEGORIES = {
    "data_breach",
    "ransomware",
    "takedown",
    "forum_breach",
    "vulnerability",
    "other",
}
STATUSES = {
    "claim",
    "alleged",
    "unverified",
    "confirmed",
    "denied",
    "resolved",
    "verified",
}
URL_FIELDS = ("sourceProfileUrl", "sourcePostUrl", "referenceUrl")


def load_jsonl(path, errors):
    records = []
    try:
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    errors.append(f"{path.relative_to(ROOT)}:{line_number}: blank lines are not allowed")
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as error:
                    errors.append(
                        f"{path.relative_to(ROOT)}:{line_number}: invalid JSON: {error.msg}"
                    )
    except OSError as error:
        errors.append(f"Cannot read {path.relative_to(ROOT)}: {error}")
    return records


def validate_record(record, path, line_number, known_sources, errors):
    location = f"{path.relative_to(ROOT)}:{line_number}"
    if not isinstance(record, dict):
        errors.append(f"{location}: incident must be a JSON object")
        return

    missing = REQUIRED_FIELDS - record.keys()
    if missing:
        errors.append(f"{location}: missing fields: {', '.join(sorted(missing))}")

    if type(record.get("id")) is not int:
        errors.append(f"{location}: id must be an integer")
    for field in ("organisation", "summary", "reportedAt", "sourceHandle"):
        if not isinstance(record.get(field), str) or not record[field]:
            errors.append(f"{location}: {field} must be a non-empty string")
    category = record.get("category")
    if not isinstance(category, str) or category not in CATEGORIES:
        errors.append(f"{location}: unsupported category {category!r}")
    status = record.get("status")
    if not isinstance(status, str) or status not in STATUSES:
        errors.append(f"{location}: unsupported status {status!r}")
    for field in ("major", "indiaRelated", "reportedHasTime"):
        if type(record.get(field)) is not bool:
            errors.append(f"{location}: {field} must be a boolean")

    try:
        datetime.fromisoformat(record["reportedAt"].replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError):
        errors.append(f"{location}: reportedAt must be an ISO date or datetime")

    source = record.get("sourceHandle")
    also_reported_by = record.get("alsoReportedBy")
    if not isinstance(source, str) or source not in known_sources:
        errors.append(f"{location}: unknown sourceHandle {source!r}")
    if not isinstance(also_reported_by, list) or any(
        not isinstance(handle, str) for handle in also_reported_by
    ):
        errors.append(f"{location}: alsoReportedBy must be a list of source handles")
    else:
        if len(also_reported_by) != len(set(also_reported_by)):
            errors.append(f"{location}: alsoReportedBy contains duplicate handles")
        if source in also_reported_by:
            errors.append(f"{location}: sourceHandle is repeated in alsoReportedBy")
        unknown = set(also_reported_by) - known_sources
        if unknown:
            errors.append(f"{location}: unknown alsoReportedBy handles: {', '.join(sorted(unknown))}")

    for field in URL_FIELDS:
        value = record.get(field)
        if value is None:
            continue
        try:
            parsed = urlparse(value) if isinstance(value, str) else None
        except ValueError:
            parsed = None
        if parsed is None or parsed.scheme not in {"http", "https"} or not parsed.netloc:
            errors.append(f"{location}: {field} must be an absolute HTTP(S) URL or null")


def main():
    errors = []
    try:
        metadata = json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"Cannot read data/sources.json: {error}", file=sys.stderr)
        return 1

    if not isinstance(metadata, dict):
        print("data/sources.json: root value must be an object", file=sys.stderr)
        return 1
    source_rows = metadata.get("sources")
    if not isinstance(source_rows, list):
        print("data/sources.json: sources must be a list", file=sys.stderr)
        return 1
    handles = [source.get("handle") for source in source_rows if isinstance(source, dict)]
    if len(handles) != len(source_rows) or any(not isinstance(handle, str) for handle in handles):
        print("data/sources.json: every source must have a string handle", file=sys.stderr)
        return 1
    if len(handles) != len(set(handles)):
        print("data/sources.json: source handles must be unique", file=sys.stderr)
        return 1
    known_sources = set(handles)

    data_files = sorted(
        path
        for path in DATA_DIR.glob("incidents-*.jsonl")
        if re.fullmatch(r"incidents-\d{4}\.jsonl", path.name)
    )
    if not data_files:
        errors.append("No primary incidents-NNNN.jsonl files found")

    incidents = []
    seen_ids = set()
    source_counts = Counter()
    previous_key = None
    for path in data_files:
        records = load_jsonl(path, errors)
        for line_number, record in enumerate(records, start=1):
            validate_record(record, path, line_number, known_sources, errors)
            if not isinstance(record, dict):
                continue
            incident_id = record.get("id")
            reported_at = record.get("reportedAt")
            if type(incident_id) is int and isinstance(reported_at, str):
                if incident_id in seen_ids:
                    errors.append(f"{path.relative_to(ROOT)}:{line_number}: duplicate incident id {incident_id}")
                seen_ids.add(incident_id)
                sort_key = (reported_at, incident_id)
                if previous_key is not None and sort_key < previous_key:
                    errors.append(f"{path.relative_to(ROOT)}:{line_number}: primary incidents are not sorted")
                previous_key = sort_key
            source = record.get("sourceHandle")
            also_reported_by = record.get("alsoReportedBy")
            if isinstance(source, str) and source in known_sources:
                source_counts[source] += 1
            if isinstance(also_reported_by, list):
                source_counts.update(
                    handle
                    for handle in also_reported_by
                    if isinstance(handle, str) and handle in known_sources
                )
            incidents.append(record)

    counts = metadata.get("counts")
    if not isinstance(counts, dict):
        errors.append("data/sources.json: counts must be an object")
        counts = {}
    expected_counts = {
        "total": len(incidents),
        "major": sum(record.get("major") is True for record in incidents if isinstance(record, dict)),
        "indiaRelated": sum(record.get("indiaRelated") is True for record in incidents if isinstance(record, dict)),
        "sources": len(known_sources),
    }
    for field, actual in expected_counts.items():
        if counts.get(field) != actual:
            errors.append(f"data/sources.json: counts.{field} is {counts.get(field)!r}, expected {actual}")

    for source in source_rows:
        handle = source["handle"]
        if source.get("incidentCount") != source_counts[handle]:
            errors.append(
                f"data/sources.json: {handle} incidentCount is {source.get('incidentCount')!r}, "
                f"expected {source_counts[handle]} including cross-source reports"
            )

    for subset_paths, flag in (
        (
            tuple(
                sorted(
                    path
                    for path in DATA_DIR.glob("incidents-major-*.jsonl")
                    if re.fullmatch(r"incidents-major-\d{4}\.jsonl", path.name)
                )
            ),
            "major",
        ),
        ((DATA_DIR / "incidents-india.jsonl",), "indiaRelated"),
    ):
        subset_records = []
        for subset_path in subset_paths:
            subset_records.extend(load_jsonl(subset_path, errors))
        expected_records = [record for record in incidents if isinstance(record, dict) and record.get(flag) is True]
        if subset_records != expected_records:
            errors.append(
                f"{', '.join(path.relative_to(ROOT).as_posix() for path in subset_paths)} "
                f"does not exactly match the primary records with {flag}=true"
            )

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1

    print(
        f"Archive validation passed: {len(incidents):,} incidents, "
        f"{len(known_sources)} sources, {len(data_files)} primary files."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
