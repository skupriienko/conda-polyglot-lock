"""Integration tests for conda-polyglot-lock CLI, MCP server, and 0-Cyrillic purity."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from conda_polyglot_lock.cli import main as cli_main
from conda_polyglot_lock.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_and_mcp_roundtrip(tmp_path: Path) -> None:
    req = tmp_path / "requirements.txt"
    req.write_text("numpy==2.1.0\n", encoding="utf-8")
    env = tmp_path / "environment.yml"
    env.write_text(
        "name: test\nchannels:\n  - conda-forge\ndependencies:\n  - numpy=2.1.0\n", encoding="utf-8"
    )

    assert (
        cli_main(["translate", str(req), "--from", "requirements.txt", "--to", "pyproject.toml"])
        == 0
    )
    assert cli_main(["drift", str(req), str(env)]) == 0
    assert cli_main(["synthesize-conda", "numpy==2.1.0"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    graph = tmp_path / "graph.json"
    graph.write_text('{"nodes": [{"name": "app", "license": "MIT", "deps": []}]}', encoding="utf-8")
    assert cli_main(["license-audit", str(graph)]) == 0

    deps = tmp_path / "deps.json"
    deps.write_text('{"dependencies": [{"name": "app", "maintainers_count": 3}]}', encoding="utf-8")
    assert cli_main(["risk-score", str(deps)]) == 0

    cands = tmp_path / "cands.json"
    cands.write_text(
        '{"candidates": [{"name": "app", "is_major": false, "transitive_depth": 0}]}',
        encoding="utf-8",
    )
    assert cli_main(["upgrade-plan", str(cands)]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "polyglot_audit_kantian_licenses",
                "arguments": {"nodes": [{"name": "app", "license": "MIT", "deps": []}]},
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 3
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 7
    assert resps[2]["result"]["isError"] is False


def test_zero_cyrillic_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            assert not cyrillic.search(p.read_text(encoding="utf-8")), f"Cyrillic found in {p}"
