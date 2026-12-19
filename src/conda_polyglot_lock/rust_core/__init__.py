"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'conda-polyglot-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def audit_kantian_licenses_raw(
    nodes: Sequence[Mapping[str, Any]],
    *,
    policy: str = "permissive",
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(n) for n in nodes]
    res = _dispatch("audit_kantian_licenses", {"nodes": norm, "policy": policy}, backend)
    return res if res is not None else fallback.audit_kantian_licenses(norm, policy=policy)


def score_pyrisk_raw(
    dependencies: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(d) for d in dependencies]
    res = _dispatch("score_pyrisk", {"dependencies": norm}, backend)
    return res if res is not None else fallback.score_pyrisk(norm)


def plan_evopip_upgrades_raw(
    candidates: Sequence[Mapping[str, Any]],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(c) for c in candidates]
    res = _dispatch("plan_evopip_upgrades", {"candidates": norm}, backend)
    return res if res is not None else fallback.plan_evopip_upgrades(norm)


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    nodes = [
        {"name": "app", "license": "MIT", "deps": ["lib_a"]},
        {"name": "lib_a", "license": "Apache-2.0", "deps": []},
    ]
    deps = [
        {
            "name": "sample",
            "maintainers_count": 2,
            "days_since_release": 90,
            "pinned": True,
            "transitive_depth": 1,
            "has_install_hooks": False,
        }
    ]
    cands = [
        {"name": "a", "is_major": False, "transitive_depth": 1, "deps": []},
        {"name": "b", "is_major": True, "transitive_depth": 0, "deps": ["a"]},
    ]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.audit_kantian_licenses(nodes, policy="permissive")
        fallback.score_pyrisk(deps)
        fallback.plan_evopip_upgrades(cands)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            audit_kantian_licenses_raw(nodes, policy="permissive", backend="rust")
            score_pyrisk_raw(deps, backend="rust")
            plan_evopip_upgrades_raw(cands, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
