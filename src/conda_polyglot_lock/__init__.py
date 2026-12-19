"""Zero-dependency Conda/Python/Rust polyglot lockfile translator, drift detector, Kantian SPDX prover, PyRisk scorer, and EvoPip wave planner."""

from __future__ import annotations

from .manifests import detect_drift, parse_manifest, synthesize_conda_env, translate_manifest
from .models import LicenseNode, PolyglotPackage, PyRiskDependency, UpgradeCandidate
from .rust_core import (
    audit_kantian_licenses_raw,
    benchmark_backends,
    ping_raw,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
    using_rust_backend,
)

__version__ = "1.0.2"

__all__ = [
    "LicenseNode",
    "PolyglotPackage",
    "PyRiskDependency",
    "UpgradeCandidate",
    "__version__",
    "audit_kantian_licenses_raw",
    "benchmark_backends",
    "detect_drift",
    "parse_manifest",
    "ping_raw",
    "plan_evopip_upgrades_raw",
    "score_pyrisk_raw",
    "synthesize_conda_env",
    "translate_manifest",
    "using_rust_backend",
]
