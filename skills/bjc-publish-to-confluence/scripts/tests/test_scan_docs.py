#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Tests for scan-docs.py"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from scan_docs import scan_docs


def test_nonexistent_path():
    result = scan_docs(Path("/nonexistent/path/that/does/not/exist"))
    assert result["status"] == "fail"
    assert result["files"] == []
    assert any(f["severity"] == "critical" for f in result["findings"])


def test_empty_directory():
    with tempfile.TemporaryDirectory() as tmp:
        result = scan_docs(Path(tmp))
    assert result["status"] == "warning"
    assert result["files"] == []
    assert any(f["severity"] == "high" for f in result["findings"])


def test_draft_files_excluded():
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        (tmpdir / "_draft.md").write_text("# Draft")
        (tmpdir / "architecture.md").write_text("# Arch")
        result = scan_docs(tmpdir)
    assert result["status"] == "pass"
    assert len(result["files"]) == 1
    assert result["files"][0]["stem"] == "architecture"


def test_nested_structure():
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        subdir = tmpdir / "adrs"
        subdir.mkdir()
        (tmpdir / "solution-design.md").write_text("# Design")
        (subdir / "adr-001.md").write_text("# ADR 001")
        (subdir / "adr-002.md").write_text("# ADR 002")
        result = scan_docs(tmpdir)
    assert result["status"] == "pass"
    assert len(result["files"]) == 3
    depths = {f["stem"]: f["depth"] for f in result["files"]}
    assert depths["solution-design"] == 0
    assert depths["adr-001"] == 1
    assert depths["adr-002"] == 1


def test_only_draft_files():
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        (tmpdir / "_wip.md").write_text("# WIP")
        (tmpdir / "_todo.md").write_text("# TODO")
        result = scan_docs(tmpdir)
    assert result["status"] == "warning"
    assert result["files"] == []


def test_result_schema():
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        (tmpdir / "arch.md").write_text("# Arch")
        result = scan_docs(tmpdir)
    assert "script" in result
    assert "version" in result
    assert "scan_path" in result
    assert "timestamp" in result
    assert "status" in result
    assert "findings" in result
    assert "summary" in result
    assert "files" in result
    assert result["files"][0]["parts"] == ["arch.md"]


if __name__ == "__main__":
    tests = [
        test_nonexistent_path,
        test_empty_directory,
        test_draft_files_excluded,
        test_nested_structure,
        test_only_draft_files,
        test_result_schema,
    ]
    passed = failed = 0
    for test in tests:
        try:
            test()
            print(f"  PASS  {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL  {test.__name__}: {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
