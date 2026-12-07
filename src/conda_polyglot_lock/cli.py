"""Command-line interface for conda-polyglot-lock (9 subcommands)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .license_guard import verify_license_token
from .manifests import detect_drift, synthesize_conda_env, translate_manifest
from .rust_core import (
    audit_kantian_licenses_raw,
    benchmark_backends,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
)


def _emit(data: Any) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="conda-polyglot-lock",
        description="Polyglot lockfile translator, Kantian SPDX prover, PyRisk scorer, and EvoPip planner.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tr = sub.add_parser("translate", help="Translate manifest between requirements.txt, environment.yml, pyproject.toml, json")
    p_tr.add_argument("input_file", type=Path)
    p_tr.add_argument("--from", dest="source_format", required=True)
    p_tr.add_argument("--to", dest="target_format", required=True)

    p_dr = sub.add_parser("drift", help="Detect package/version drift between two polyglot manifests")
    p_dr.add_argument("left_file", type=Path)
    p_dr.add_argument("right_file", type=Path)
    p_dr.add_argument("--left-format", default="requirements.txt")
    p_dr.add_argument("--right-format", default="environment.yml")

    p_syn = sub.add_parser("synthesize-conda", help="Synthesize deterministic Conda environment.yml")
    p_syn.add_argument("packages", nargs="+", help="Package specs such as numpy==2.1.0")
    p_syn.add_argument("--name", default="polyglot-env")
    p_syn.add_argument("--channel", action="append", dest="channels")

    p_lic = sub.add_parser("license-audit", help="Run Kantian transitive SPDX license contamination audit")
    p_lic.add_argument("input_json", type=Path)
    p_lic.add_argument("--policy", default="permissive", choices=["permissive", "weak-copyleft", "copyleft"])

    p_risk = sub.add_parser("risk-score", help="Score PyRisk supply-chain risk for dependencies JSON")
    p_risk.add_argument("input_json", type=Path)

    p_evo = sub.add_parser("upgrade-plan", help="Plan EvoPip topological upgrade waves")
    p_evo.add_argument("input_json", type=Path)

    p_vlic = sub.add_parser("verify-license", help="Verify Community Seed or commercial license token")
    p_vlic.add_argument("--token", default=None)

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "translate":
        res = translate_manifest(
            args.source_format,
            args.target_format,
            args.input_file.read_text(encoding="utf-8"),
        )
        _emit(res)
        return 0
    if args.command == "drift":
        res = detect_drift(
            args.left_format,
            args.left_file.read_text(encoding="utf-8"),
            args.right_format,
            args.right_file.read_text(encoding="utf-8"),
        )
        _emit(res)
        return 0 if res["in_sync"] else 1
    if args.command == "synthesize-conda":
        res = synthesize_conda_env(
            args.packages,
            name=args.name,
            channels=args.channels or ("conda-forge",),
        )
        _emit(res)
        return 0
    if args.command == "license-audit":
        raw = json.loads(args.input_json.read_text(encoding="utf-8"))
        nodes = raw["nodes"] if isinstance(raw, dict) else raw
        res = audit_kantian_licenses_raw(nodes, policy=args.policy)
        _emit(res)
        return 0 if res["compliant"] else 1
    if args.command == "risk-score":
        raw = json.loads(args.input_json.read_text(encoding="utf-8"))
        deps = raw["dependencies"] if isinstance(raw, dict) else raw
        _emit(score_pyrisk_raw(deps))
        return 0
    if args.command == "upgrade-plan":
        raw = json.loads(args.input_json.read_text(encoding="utf-8"))
        cands = raw["candidates"] if isinstance(raw, dict) else raw
        _emit(plan_evopip_upgrades_raw(cands))
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token))
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations))
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
