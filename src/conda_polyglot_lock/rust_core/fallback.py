"""Pure-Python fallback implementation matching Pure Safe Rust worker parity."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

_PERMISSIVE = {"MIT", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "APACHE-2.0", "ISC", "0BSD", "UNLICENSE"}
_WEAK_COPYLEFT = {"MPL-2.0", "LGPL-2.1", "LGPL-3.0"}
_STRONG_COPYLEFT = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "SSPL-1.0"}


def _license_rank(spdx: str) -> int:
    s = spdx.strip().upper()
    if s in _PERMISSIVE:
        return 0
    if s in _WEAK_COPYLEFT:
        return 1
    if s in _STRONG_COPYLEFT:
        return 2
    return 3


def ping() -> dict[str, Any]:
    return {"worker": "conda-polyglot-python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def audit_kantian_licenses(
    nodes: Sequence[Mapping[str, Any]],
    *,
    policy: str = "permissive",
) -> dict[str, Any]:
    max_allowed = 0 if policy == "permissive" else (1 if policy == "weak-copyleft" else 2)
    lic_map: dict[str, str] = {}
    deps_map: dict[str, list[str]] = {}

    for item in nodes:
        name = str(item.get("name", "")).strip()
        if not name:
            continue
        lic = str(item.get("license", "UNKNOWN")).strip()
        raw_deps = item.get("deps") or []
        deps = [str(d).strip() for d in raw_deps if str(d).strip()]
        lic_map[name] = lic
        deps_map[name] = deps

    violations: list[dict[str, Any]] = []
    for root_name in sorted(lic_map):
        root_lic = lic_map[root_name]
        stack: list[tuple[str, list[str]]] = [(root_name, [root_name])]
        visited: set[str] = set()
        while stack:
            curr, path = stack.pop()
            if curr in visited:
                continue
            visited.add(curr)
            curr_lic = lic_map.get(curr, "UNKNOWN")
            if _license_rank(curr_lic) > max_allowed:
                violations.append(
                    {
                        "root": root_name,
                        "root_license": root_lic,
                        "offending_package": curr,
                        "offending_license": curr_lic,
                        "contamination_path": " -> ".join(path),
                    }
                )
            for ch in deps_map.get(curr, []):
                if ch not in visited:
                    stack.append((ch, [*path, ch]))

    return {
        "policy": policy,
        "node_count": len(lic_map),
        "violation_count": len(violations),
        "compliant": len(violations) == 0,
        "violations": violations,
    }


def score_pyrisk(dependencies: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    scored: list[dict[str, Any]] = []
    max_risk = 0
    high_risk_count = 0

    for item in dependencies:
        name = str(item.get("name", "unknown")).strip()
        maintainers = max(0, int(item.get("maintainers_count", 1)))
        days_stale = max(0, int(item.get("days_since_release", 0)))
        pinned = bool(item.get("pinned", True))
        depth = max(0, int(item.get("transitive_depth", 1)))
        install_hooks = bool(item.get("has_install_hooks", False))

        score = 0
        if maintainers <= 1:
            score += 30
        elif maintainers == 2:
            score += 10
        if days_stale >= 730:
            score += 25
        elif days_stale >= 365:
            score += 12
        if not pinned:
            score += 20
        if install_hooks:
            score += 15
        score += min(depth * 3, 10)
        score = max(0, min(score, 100))

        max_risk = max(max_risk, score)
        if score >= 60:
            high_risk_count += 1
        tier = "HIGH" if score >= 60 else ("MEDIUM" if score >= 30 else "LOW")
        scored.append({"name": name, "risk_score": score, "risk_tier": tier})

    return {
        "package_count": len(scored),
        "max_risk_score": max_risk,
        "high_risk_count": high_risk_count,
        "packages": scored,
    }


def plan_evopip_upgrades(candidates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    items: list[tuple[str, bool, int, list[str]]] = []
    for c in candidates:
        name = str(c.get("name", "")).strip()
        if not name:
            continue
        is_major = bool(c.get("is_major", False))
        depth = int(c.get("transitive_depth", 0))
        deps = [str(d).strip() for d in (c.get("deps") or [])]
        items.append((name, is_major, depth, deps))

    items.sort(key=lambda item: (-item[2], item[1], item[0]))

    waves: list[dict[str, Any]] = []
    minor_batch: list[str] = []
    wave_num = 1
    for name, is_major, _, _ in items:
        if is_major:
            if minor_batch:
                waves.append(
                    {"wave": wave_num, "kind": "batched_minor_patch", "packages": minor_batch}
                )
                minor_batch = []
                wave_num += 1
            waves.append({"wave": wave_num, "kind": "isolated_major_gate", "packages": [name]})
            wave_num += 1
        else:
            minor_batch.append(name)

    if minor_batch:
        waves.append({"wave": wave_num, "kind": "batched_minor_patch", "packages": minor_batch})

    return {"wave_count": len(waves), "waves": waves}
