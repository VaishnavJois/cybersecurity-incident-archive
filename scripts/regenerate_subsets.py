#!/usr/bin/env python3
"""Regenerate the archive's major and India JSONL subsets from primary records.

Run without arguments to write the derived files. Use --check in CI to fail
when committed derived files differ from what the primary records produce.
"""

import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
MAJOR_LIMIT_BYTES = 3_400_000


def primary_files():
    return sorted(
        path
        for path in DATA_DIR.glob("incidents-*.jsonl")
        if re.fullmatch(r"incidents-\\d{4}\\.jsonl", path.name)
    )


def derive_records():
    major = []
    india = []
    files = primary_files()
    if not files:
        raise ValueError("No primary incidents-NNNN.jsonl files found")

    for path in files:
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    raise ValueError(f"{path.relative_to(ROOT)}:{line_number}: blank line")
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(
                        f"{path.relative_to(ROOT)}:{line_number}: invalid JSON: {error.msg}"
                    ) from error
                if not isinstance(record, dict):
                    raise ValueError(
                        f"{path.relative_to(ROOT)}:{line_number}: incident must be an object"
                    )
                raw_line = line if line.endswith("\\n") else line + "\\n"
                encoded = raw_line.encode("utf-8")
                if record.get("major") is True:
                    major.append(encoded)
                if record.get("indiaRelated") is True:
                    india.append(encoded)

    return major, india


def build_outputs(major, india):
    outputs = {}
    chunks = []
    current = []
    current_size = 0

    for line in major:
        if len(line) > MAJOR_LIMIT_BYTES:
            raise ValueError("A major incident record exceeds the output part size limit")
        if current and current_size + len(line) > MAJOR_LIMIT_BYTES:
            chunks.append(current)
            current = []
            current_size = 0
        current.append(line)
        current_size += len(line)

    if current:
        chunks.append(current)

    for index, chunk in enumerate(chunks, start=1):
        outputs[DATA_DIR / f"incidents-major-{index:04d}.jsonl"] = b"".join(chunk)
    outputs[DATA_DIR / "incidents-india.jsonl"] = b"".join(india)
    return outputs


def existing_derived_paths():
    major_paths = set(DATA_DIR.glob("incidents-major-*.jsonl"))
    return {
        path
        for path in major_paths
        if re.fullmatch(r"incidents-major-\\d{4}\\.jsonl", path.name)
    } | {DATA_DIR / "incidents-india.jsonl"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="check that committed derived files match primary records without writing",
    )
    args = parser.parse_args()

    try:
        major, india = derive_records()
        outputs = build_outputs(major, india)
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    expected_paths = set(outputs)
    existing_paths = existing_derived_paths()
    mismatches = []

    for path, expected in outputs.items():
        if not path.exists():
            mismatches.append(f"missing {path.relative_to(ROOT)}")
        elif path.read_bytes() != expected:
            mismatches.append(f"out of date {path.relative_to(ROOT)}")

    for path in sorted(existing_paths - expected_paths):
        mismatches.append(f"obsolete {path.relative_to(ROOT)}")

    if args.check:
        if mismatches:
            print("Derived archive subsets are stale:", file=sys.stderr)
            print("\\n".join(f"  - {item}" for item in mismatches), file=sys.stderr)
            print(
                "Run: python3 scripts/regenerate_subsets.py",
                file=sys.stderr,
            )
            return 1
        print(
            f"Derived subsets are current: {len(major):,} major and "
            f"{len(india):,} India-related records."
        )
        return 0

    for path in existing_paths - expected_paths:
        path.unlink()
    for path, content in outputs.items():
        path.write_bytes(content)

    print(
        f"Regenerated derived subsets: {len(major):,} major records in "
        f"{sum(path.name.startswith('incidents-major-') for path in outputs)} parts; "
        f"{len(india):,} India-related records."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
