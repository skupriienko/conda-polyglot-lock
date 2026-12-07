"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for conda-polyglot-lock."""
from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .license_guard import verify_license_token
from .manifests import detect_drift, synthesize_conda_env, translate_manifest
from .rust_core import (
    audit_kantian_licenses_raw,
    benchmark_backends,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
)

SERVER_NAME = "conda-polyglot-lock-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "polyglot_translate_manifest",
        "description": "Translate dependency manifests across requirements.txt, environment.yml, pyproject.toml, and json.",
        "inputSchema": {
            "type": "object",
            "required": ["source_format", "target_format", "content"],
            "properties": {
                "source_format": {"type": "string"},
                "target_format": {"type": "string"},
                "content": {"type": "string"},
            },
        },
    },
    {
        "name": "polyglot_detect_drift",
        "description": "Detect package presence and version drift between two polyglot manifests.",
        "inputSchema": {
            "type": "object",
            "required": ["left_format", "left_content", "right_format", "right_content"],
            "properties": {
                "left_format": {"type": "string"},
                "left_content": {"type": "string"},
                "right_format": {"type": "string"},
                "right_content": {"type": "string"},
            },
        },
    },
    {
        "name": "polyglot_synthesize_conda",
        "description": "Synthesize a deterministic Conda environment.yml from package specifications.",
        "inputSchema": {
            "type": "object",
            "required": ["packages"],
            "properties": {
                "packages": {"type": "array"},
                "name": {"type": "string"},
                "channels": {"type": "array"},
            },
        },
    },
    {
        "name": "polyglot_audit_kantian_licenses",
        "description": "Prove transitive SPDX license compliance across a dependency graph.",
        "inputSchema": {
            "type": "object",
            "required": ["nodes"],
            "properties": {"nodes": {"type": "array"}, "policy": {"type": "string"}},
        },
    },
    {
        "name": "polyglot_score_pyrisk",
        "description": "Compute deterministic PyRisk supply-chain risk scores for dependencies.",
        "inputSchema": {
            "type": "object",
            "required": ["dependencies"],
            "properties": {"dependencies": {"type": "array"}},
        },
    },
    {
        "name": "polyglot_plan_evopip_upgrades",
        "description": "Plan EvoPip topological upgrade waves isolating major version bumps.",
        "inputSchema": {
            "type": "object",
            "required": ["candidates"],
            "properties": {"candidates": {"type": "array"}},
        },
    },
    {
        "name": "polyglot_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "polyglot_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "polyglot_translate_manifest":
        return translate_manifest(
            str(args["source_format"]),
            str(args["target_format"]),
            str(args["content"]),
        )
    if name == "polyglot_detect_drift":
        return detect_drift(
            str(args["left_format"]),
            str(args["left_content"]),
            str(args["right_format"]),
            str(args["right_content"]),
        )
    if name == "polyglot_synthesize_conda":
        return synthesize_conda_env(
            args["packages"],
            name=str(args.get("name", "polyglot-env")),
            channels=args.get("channels", ("conda-forge",)),
        )
    if name == "polyglot_audit_kantian_licenses":
        return audit_kantian_licenses_raw(
            args["nodes"],
            policy=str(args.get("policy", "permissive")),
        )
    if name == "polyglot_score_pyrisk":
        return score_pyrisk_raw(args["dependencies"])
    if name == "polyglot_plan_evopip_upgrades":
        return plan_evopip_upgrades_raw(args["candidates"])
    if name == "polyglot_verify_license":
        return verify_license_token(args.get("token"))
    if name == "polyglot_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(payload)}], "isError": False},
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps({"error": str(exc)})}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
