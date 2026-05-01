#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Scan a directory for publishable architecture docs.

Returns JSON with a list of publishable .md files and their proposed hierarchy.
Files prefixed with _ are treated as drafts and excluded.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def scan_docs(scan_path: Path) -> dict:
    findings = []

    if not scan_path.exists():
        findings.append({
            "severity": "critical",
            "category": "structure",
            "location": {"file": str(scan_path), "line": 0},
            "issue": f"Scan path does not exist: {scan_path}",
            "fix": "Ensure _bmad-output/planning-artifacts/ exists and contains architecture docs",
        })
        return _result("fail", str(scan_path), findings, [])

    files = []
    for md_file in sorted(scan_path.rglob("*.md")):
        if md_file.name.startswith("_"):
            continue
        relative = md_file.relative_to(scan_path)
        files.append({
            "path": str(md_file),
            "relative": str(relative),
            "stem": md_file.stem,
            "depth": len(relative.parts) - 1,
            "parts": list(relative.parts),
        })

    if not files:
        findings.append({
            "severity": "high",
            "category": "structure",
            "location": {"file": str(scan_path), "line": 0},
            "issue": "No publishable markdown files found",
            "fix": "Add .md files to the scan path, or remove _ prefix from drafts you want to publish",
        })

    status = "pass" if files else "warning"
    return _result(status, str(scan_path), findings, files)


def _result(status: str, scan_path: str, findings: list, files: list) -> dict:
    return {
        "script": "scan-docs",
        "version": "1.0.0",
        "scan_path": scan_path,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "findings": findings,
        "summary": {
            "total": len(findings),
            "critical": sum(1 for f in findings if f["severity"] == "critical"),
            "high": sum(1 for f in findings if f["severity"] == "high"),
            "medium": sum(1 for f in findings if f["severity"] == "medium"),
            "low": sum(1 for f in findings if f["severity"] == "low"),
        },
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Scan a directory for publishable architecture docs (.md files, excluding _-prefixed drafts)."
    )
    parser.add_argument(
        "scan_path",
        type=Path,
        help="Directory to scan (typically _bmad-output/planning-artifacts/)",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Write JSON output to this file (default: stdout)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print diagnostics to stderr",
    )
    args = parser.parse_args()

    if args.verbose:
        print(f"Scanning: {args.scan_path}", file=sys.stderr)

    result = scan_docs(args.scan_path)
    output_json = json.dumps(result, indent=2)

    if args.output:
        args.output.write_text(output_json)
        if args.verbose:
            print(f"Output written to: {args.output}", file=sys.stderr)
    else:
        print(output_json)

    sys.exit(1 if result["status"] == "fail" else 0)


if __name__ == "__main__":
    main()
