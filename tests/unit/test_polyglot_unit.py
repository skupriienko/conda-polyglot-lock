"""Unit tests for conda-polyglot-lock."""
from __future__ import annotations

from conda_polyglot_lock import (
    LicenseNode,
    PolyglotPackage,
    PyRiskDependency,
    UpgradeCandidate,
    audit_kantian_licenses_raw,
    detect_drift,
    issue_offline_token,
    ping_raw,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
    synthesize_conda_env,
    translate_manifest,
    using_rust_backend,
    verify_license_token,
)


def test_rust_parity_kantian_pyrisk_and_evopip() -> None:
    assert using_rust_backend()
    assert ping_raw(backend="rust")["forbid_unsafe"] is True

    nodes = [
        LicenseNode("app", "MIT", ("lib_a",)).to_dict(),
        LicenseNode("lib_a", "Apache-2.0", ("gpl_dep",)).to_dict(),
        LicenseNode("gpl_dep", "GPL-3.0", ()).to_dict(),
    ]
    r_lic = audit_kantian_licenses_raw(nodes, policy="permissive", backend="rust")
    p_lic = audit_kantian_licenses_raw(nodes, policy="permissive", backend="python")
    assert r_lic == p_lic
    assert r_lic["compliant"] is False
    assert r_lic["violation_count"] == 3

    deps = [
        PyRiskDependency("abandoned", 1, 900, False, 2, True).to_dict(),
        PyRiskDependency("healthy", 5, 10, True, 0, False).to_dict(),
    ]
    r_risk = score_pyrisk_raw(deps, backend="rust")
    p_risk = score_pyrisk_raw(deps, backend="python")
    assert r_risk == p_risk
    assert r_risk["high_risk_count"] == 1
    assert r_risk["packages"][0]["risk_tier"] == "HIGH"
    assert r_risk["packages"][1]["risk_tier"] == "LOW"

    cands = [
        UpgradeCandidate("minor_a", False, 2, []).to_dict(),
        UpgradeCandidate("major_b", True, 1, ["minor_a"]).to_dict(),
        UpgradeCandidate("minor_c", False, 0, []).to_dict(),
    ]
    r_evo = plan_evopip_upgrades_raw(cands, backend="rust")
    p_evo = plan_evopip_upgrades_raw(cands, backend="python")
    assert r_evo == p_evo
    assert r_evo["wave_count"] == 3
    assert r_evo["waves"][1]["kind"] == "isolated_major_gate"


def test_manifest_translation_drift_and_license() -> None:
    pkg = PolyglotPackage("numpy", "2.1.0", "conda")
    assert pkg.to_dict()["name"] == "numpy"

    req_txt = "numpy==2.1.0\nscipy==1.14.0\n"
    tr = translate_manifest("requirements.txt", "environment.yml", req_txt)
    assert tr["package_count"] == 2
    assert "numpy=2.1.0" in tr["rendered"]

    drift_ok = detect_drift("requirements.txt", req_txt, "environment.yml", tr["rendered"])
    assert drift_ok["in_sync"] is True

    drift_bad = detect_drift("requirements.txt", "numpy==2.0.0\n", "environment.yml", tr["rendered"])
    assert drift_bad["in_sync"] is False
    assert len(drift_bad["version_mismatches"]) == 1
    assert drift_bad["only_in_right"] == ["scipy"]

    syn = synthesize_conda_env(["pandas==2.2.2"], name="data-env")
    assert "name: data-env" in syn["yaml"]

    tok = issue_offline_token("acme", "org")
    assert verify_license_token(tok)["valid"] is True
    assert verify_license_token("polyglot_offline_acme_org_bad")["valid"] is False
