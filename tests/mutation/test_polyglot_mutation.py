"""Deterministic mutation tests for conda-polyglot-lock."""

from __future__ import annotations

from conda_polyglot_lock import (
    audit_kantian_licenses_raw,
    detect_drift,
    plan_evopip_upgrades_raw,
)


def test_mutation_one_copyleft_dep_breaks_compliance() -> None:
    clean = [
        {"name": "app", "license": "MIT", "deps": ["leaf"]},
        {"name": "leaf", "license": "Apache-2.0", "deps": []},
    ]
    contaminated = [
        {"name": "app", "license": "MIT", "deps": ["leaf"]},
        {"name": "leaf", "license": "GPL-3.0", "deps": []},
    ]
    assert audit_kantian_licenses_raw(clean, policy="permissive")["compliant"] is True
    assert audit_kantian_licenses_raw(contaminated, policy="permissive")["compliant"] is False


def test_mutation_major_flag_isolates_wave() -> None:
    minor_only = [
        {"name": "a", "is_major": False, "transitive_depth": 0, "deps": []},
        {"name": "b", "is_major": False, "transitive_depth": 0, "deps": []},
    ]
    with_major = [
        {"name": "a", "is_major": False, "transitive_depth": 0, "deps": []},
        {"name": "b", "is_major": True, "transitive_depth": 0, "deps": []},
    ]
    assert plan_evopip_upgrades_raw(minor_only)["wave_count"] == 1
    assert plan_evopip_upgrades_raw(with_major)["wave_count"] == 2


def test_mutation_version_bump_triggers_drift() -> None:
    assert (
        detect_drift("requirements.txt", "numpy==2.1.0\n", "requirements.txt", "numpy==2.1.0\n")[
            "in_sync"
        ]
        is True
    )
    assert (
        detect_drift("requirements.txt", "numpy==2.1.0\n", "requirements.txt", "numpy==2.2.0\n")[
            "in_sync"
        ]
        is False
    )
