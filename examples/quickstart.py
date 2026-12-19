"""Runnable quickstart for conda-polyglot-lock."""

from __future__ import annotations

from conda_polyglot_lock import (
    LicenseNode,
    PyRiskDependency,
    UpgradeCandidate,
    audit_kantian_licenses_raw,
    detect_drift,
    plan_evopip_upgrades_raw,
    score_pyrisk_raw,
    translate_manifest,
)


def main() -> None:
    req_txt = "numpy==2.1.0\nscipy==1.14.0\n"
    env_yml = translate_manifest("requirements.txt", "environment.yml", req_txt)["rendered"]
    drift = detect_drift("requirements.txt", req_txt, "environment.yml", env_yml)
    print("Drift in sync:", drift["in_sync"])

    nodes = [
        LicenseNode("app", "Apache-2.0", ("numpy", "gpl_plugin")).to_dict(),
        LicenseNode("numpy", "BSD-3-Clause", ()).to_dict(),
        LicenseNode("gpl_plugin", "GPL-3.0", ()).to_dict(),
    ]
    lic_report = audit_kantian_licenses_raw(nodes, policy="permissive")
    print(
        "License compliant:", lic_report["compliant"], "violations:", lic_report["violation_count"]
    )

    risk = score_pyrisk_raw(
        [
            PyRiskDependency("numpy", 10, 5, True, 0, False).to_dict(),
            PyRiskDependency("legacy_pkg", 1, 900, False, 2, True).to_dict(),
        ]
    )
    print("High-risk dependencies:", risk["high_risk_count"])

    waves = plan_evopip_upgrades_raw(
        [
            UpgradeCandidate("numpy", False, 1, []).to_dict(),
            UpgradeCandidate("scipy", True, 2, ["numpy"]).to_dict(),
        ]
    )
    print("Upgrade wave count:", waves["wave_count"])


if __name__ == "__main__":
    main()
