#!/usr/bin/env python3
"""Validate the exported incident data.

Layout is base plus delta: data/manifest.json lists the frozen base
parts in order, then one delta file per routine sync. Records merge
by id, with the later record winning, and counts are checked against
the merged records. The major and India subset files are base
snapshot subsets as of the manifest baseline date: they are checked
against the base records only, are not updated by delta syncs, and
regenerate at compaction.
"""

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

    # Resolve the file layout from the manifest when present. Without a
    # manifest, fall back to the primary parts alone, as before.
    manifest = None
    manifest_path = DATA_DIR / "manifest.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"Cannot read data/manifest.json: {error}")
    if isinstance(manifest, dict):
        base_names = manifest.get("baseFiles")
        delta_names = manifest.get("deltaFiles")
        if not isinstance(base_names, list) or not base_names or not all(
            isinstance(name, str) for name in base_names
        ):
            errors.append("data/manifest.json: baseFiles must be a non-empty list of paths")
            base_names = []
        if not isinstance(delta_names, list) or not all(
            isinstance(name, str) for name in delta_names
        ):
            errors.append("data/manifest.json: deltaFiles must be a list of paths")
            delta_names = []
        for name in base_names + delta_names:
            if not re.fullmatch(r"data/[A-Za-z0-9._/-]+\.jsonl", name) or ".." in name:
                errors.append(f"data/manifest.json: unsafe data path {name!r}")
        if len(base_names + delta_names) != len(set(base_names + delta_names)):
            errors.append("data/manifest.json: data files must be listed once each")
        base_files = [ROOT / name for name in base_names]
        delta_files = [ROOT / name for name in delta_names]
        deltas_dir = DATA_DIR / "deltas"
        if deltas_dir.is_dir():
            listed = {name for name in delta_names}
            for path in sorted(deltas_dir.glob("*.jsonl")):
                rel = path.relative_to(ROOT).as_posix()
                if rel not in listed:
                    errors.append(f"{rel}: delta file is not listed in data/manifest.json")
    else:
        if manifest is not None:
            errors.append("data/manifest.json: root value must be an object")
        base_files = sorted(
            path
            for path in DATA_DIR.glob("incidents-*.jsonl")
            if re.fullmatch(r"incidents-\d{4}\.jsonl", path.name)
        )
        delta_files = []
    if not base_files:
        errors.append("No primary incidents-NNNN.jsonl files found")

    # Base records must be unique by id and sorted across the parts.
    # Delta records may repeat a base id (an update) or add a new id,
    # must be unique within their own file, and must be sorted within
    # the file. Merging is by id, later record wins.
    base_incidents = []
    merged_by_id = {}
    seen_ids = set()
    previous_key = None
    for path in base_files:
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
                merged_by_id[incident_id] = record
            base_incidents.append(record)

    for path in delta_files:
        records = load_jsonl(path, errors)
        delta_seen_ids = set()
        delta_previous_key = None
        for line_number, record in enumerate(records, start=1):
            validate_record(record, path, line_number, known_sources, errors)
            if not isinstance(record, dict):
                continue
            incident_id = record.get("id")
            reported_at = record.get("reportedAt")
            if type(incident_id) is int and isinstance(reported_at, str):
                if incident_id in delta_seen_ids:
                    errors.append(f"{path.relative_to(ROOT)}:{line_number}: duplicate incident id {incident_id} in one delta file")
                delta_seen_ids.add(incident_id)
                sort_key = (reported_at, incident_id)
                if delta_previous_key is not None and sort_key < delta_previous_key:
                    errors.append(f"{path.relative_to(ROOT)}:{line_number}: delta incidents are not sorted")
                delta_previous_key = sort_key
                merged_by_id[incident_id] = record

    incidents = sorted(
        merged_by_id.values(),
        key=lambda record: (str(record.get("reportedAt")), record.get("id")),
    )
    source_counts = Counter()
    for record in incidents:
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

    if isinstance(manifest, dict):
        manifest_counts = manifest.get("counts")
        if not isinstance(manifest_counts, dict):
            errors.append("data/manifest.json: counts must be an object")
            manifest_counts = {}
        for field, actual in expected_counts.items():
            if manifest_counts.get(field) != actual:
                errors.append(
                    f"data/manifest.json: counts.{field} is {manifest_counts.get(field)!r}, "
                    f"expected {actual} from merged base plus delta records"
                )
        baseline_counts = manifest.get("baselineCounts")
        if not isinstance(baseline_counts, dict):
            errors.append("data/manifest.json: baselineCounts must be an object")
            baseline_counts = {}
        expected_baseline = {
            "total": len(base_incidents),
            "major": sum(record.get("major") is True for record in base_incidents if isinstance(record, dict)),
            "indiaRelated": sum(record.get("indiaRelated") is True for record in base_incidents if isinstance(record, dict)),
            "sources": len(known_sources),
        }
        for field, actual in expected_baseline.items():
            if baseline_counts.get(field) != actual:
                errors.append(
                    f"data/manifest.json: baselineCounts.{field} is {baseline_counts.get(field)!r}, "
                    f"expected {actual} from base records"
                )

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
        # Subsets are base snapshot subsets: check them against the base
        # records only, so a delta sync leaves validation green.
        expected_records = [record for record in base_incidents if isinstance(record, dict) and record.get(flag) is True]
        if subset_records != expected_records:
            errors.append(
                f"{', '.join(path.relative_to(ROOT).as_posix() for path in subset_paths)} "
                f"does not exactly match the base records with {flag}=true"
            )

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1

    delta_label = "delta file" if len(delta_files) == 1 else "delta files"
    print(
        f"Archive validation passed: {len(incidents):,} incidents, "
        f"{len(known_sources)} sources, {len(base_files)} base files, "
        f"{len(delta_files)} {delta_label}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
