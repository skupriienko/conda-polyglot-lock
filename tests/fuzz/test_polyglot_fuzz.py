"""Fuzz tests for conda-polyglot-lock."""

from __future__ import annotations

import io

from conda_polyglot_lock import (
    audit_kantian_licenses_raw,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
)
from conda_polyglot_lock.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_empty_and_malformed_inputs() -> None:
    assert audit_kantian_licenses_raw([])["node_count"] == 0
    assert (
        audit_kantian_licenses_raw([{"name": "", "license": "GPL-3.0", "deps": []}])["node_count"]
        == 0
    )
    assert score_pyrisk_raw([])["package_count"] == 0
    assert plan_evopip_upgrades_raw([])["wave_count"] == 0
    assert plan_evopip_upgrades_raw([{"name": "", "is_major": True}])["wave_count"] == 0


def test_fuzz_mcp_4mib_guard() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{broken\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]
