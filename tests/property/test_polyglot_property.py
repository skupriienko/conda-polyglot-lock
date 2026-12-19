"""Hypothesis property tests for conda-polyglot-lock."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from conda_polyglot_lock import (
    audit_kantian_licenses_raw,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
)


@given(
    st.integers(min_value=0, max_value=10),
    st.integers(min_value=0, max_value=2000),
    st.booleans(),
    st.integers(min_value=0, max_value=10),
    st.booleans(),
)
def test_pyrisk_score_bounded_0_100(
    maintainers: int,
    days_stale: int,
    pinned: bool,
    depth: int,
    install_hooks: bool,
) -> None:
    deps = [
        {
            "name": "pkg",
            "maintainers_count": maintainers,
            "days_since_release": days_stale,
            "pinned": pinned,
            "transitive_depth": depth,
            "has_install_hooks": install_hooks,
        }
    ]
    res = score_pyrisk_raw(deps, backend="python")
    score = res["packages"][0]["risk_score"]
    assert 0 <= score <= 100


@given(st.lists(st.booleans(), min_size=1, max_size=10))
def test_evopip_preserves_all_candidates(majors: list[bool]) -> None:
    cands = [
        {"name": f"pkg_{idx}", "is_major": m, "transitive_depth": idx % 3, "deps": []}
        for idx, m in enumerate(majors)
    ]
    res = plan_evopip_upgrades_raw(cands, backend="python")
    planned = [pkg for wave in res["waves"] for pkg in wave["packages"]]
    assert sorted(planned) == sorted(c["name"] for c in cands)


@given(st.sampled_from(["MIT", "Apache-2.0", "BSD-3-Clause"]))
def test_permissive_graphs_are_compliant(spdx: str) -> None:
    nodes = [{"name": "root", "license": spdx, "deps": []}]
    res = audit_kantian_licenses_raw(nodes, policy="permissive", backend="python")
    assert res["compliant"] is True
