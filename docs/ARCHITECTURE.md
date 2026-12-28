# `conda-polyglot-lock` Architecture

## Overview

`conda-polyglot-lock` is a zero-dependency polyglot manifest translator, drift detector, transitive **SPDX license compliance prover**, supply-chain risk scorer, and topological upgrade-wave planner (`dependencies = []`, Python 3.10+). It catches silent version divergence between `environment.yml`, `requirements.txt`, `pyproject.toml`, and `Cargo.toml` and blocks accidental transitive copyleft (e.g., GPL) contamination inside permissive builds.

The runtime exposes an 8-subcommand CLI (`conda-polyglot-lock`), a 7-tool stdio JSON-RPC 2.0 MCP server (`conda-polyglot-lock-mcp`, `MCP 2026-07-28`), and an optional Pure Safe Rust (`#![forbid(unsafe_code)]`) worker (`conda_polyglot_core`) with exact pure-Python fallback parity.

## Dual-Plane System Architecture

```text
  requirements.txt | environment.yml | pyproject.toml | JSON Graphs
                                |
                                v
  +-------------------------------------------------------------------+
  |  Public Surface: CLI (8 cmds) | Python SDK | MCP Server (7 tools) |
  |  translate | drift | synthesize-conda | license-audit |           |
  |  risk-score | upgrade-plan | benchmark | mcp                      |
  +---------------------------------+---------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |       Manifest Translator & Pure Safe Rust Core                   |
  |  manifests.py: PolyglotPackage, drift, synthesize-conda           |
  |  rust_core / conda_polyglot_core (#![forbid(unsafe_code)]):       |
  |   - Kantian Transitive SPDX License Prover (LicenseNode)          |
  |   - PyRisk Dependency Scorer (PyRiskDependency)                   |
  |   - EvoPip Topological Upgrade Wave Planner (UpgradeCandidate)    |
  +---------------------------------+---------------------------------+
                                    |
                                    v
     Deterministic JSON Reports: Drift | Compliance | Risk | Waves
```

## Module & Symbol Responsibilities

| Path / Component | Key Symbols / Commands | Responsibility |
| :--- | :--- | :--- |
| `src/conda_polyglot_lock/manifests.py` | `PolyglotPackage`, `translate`, `drift`, `synthesize-conda` | Parses `requirements.txt`, `environment.yml`, `pyproject.toml`, and JSON; detects `only_in_left`, `only_in_right`, and `version_mismatches`. |
| `src/conda_polyglot_lock/rust_core/` & `rust/` | `LicenseNode`, `audit_kantian_licenses_raw()`, `PyRiskDependency`, `UpgradeCandidate` | Pure Safe Rust (`#![forbid(unsafe_code)]`) engine with exact pure-Python fallback parity for SPDX proofs, PyRisk scoring, and EvoPip wave planning. |
| `src/conda_polyglot_lock/cli.py` | `8` subcommands | Deterministic CLI with `--json` output (`translate`, `drift`, `synthesize-conda`, `license-audit`, `risk-score`, `upgrade-plan`, `benchmark`, `mcp`). |
| `src/conda_polyglot_lock/mcp_server.py` | `conda-polyglot-lock-mcp` (`7` tools) | Exposes `polyglot_translate_manifest`, `polyglot_detect_drift`, `polyglot_synthesize_conda`, `polyglot_audit_kantian_licenses`, `polyglot_score_pyrisk`, `polyglot_plan_evopip_upgrades`, and `polyglot_benchmark`. |
| `examples/quickstart.py` | Runnable end-to-end script | Exercises `LicenseNode` and `audit_kantian_licenses_raw(..., policy="permissive")`. |

## Four Core Capabilities

1. **Manifest Translator & Drift Detector (`manifests.py`):** Normalizes heterogeneous manifest formats into `PolyglotPackage` records and highlights `only_in_left`, `only_in_right`, and `version_mismatches`.
2. **Kantian Transitive SPDX License Prover (`audit_kantian_licenses_raw`):** Walks full transitive dependency graphs (`LicenseNode`) under `permissive`, `weak-copyleft`, or `copyleft` policies.
3. **PyRisk Dependency Scorer (`polyglot_score_pyrisk`):** Scores `PyRiskDependency` records across maintainer count, days since release, signature presence, known CVEs, and unpinned version ranges.
4. **EvoPip Upgrade Wave Planner (`polyglot_plan_evopip_upgrades`):** Partitions `UpgradeCandidate` nodes into topological upgrade waves, isolating major version bumps into gated waves.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Transitive GPL pulled into permissive build | Legal / licensing violation | 9 | Unaudited nested dependency | 3 | `audit_kantian_licenses_raw()` | Run `license-audit` in CI under `policy="permissive"` |
| Local Conda vs. prod pip version drift | "Works on my machine" outage | 8 | Divergent `environment.yml` & `requirements.txt` | 4 | `conda-polyglot-lock drift` | Fail CI on `version_mismatches`, `only_in_left`, `only_in_right` |
| Unpinned risky dependency compromised | Supply-chain CVE exposure | 8 | Zero-signature / stale single-maintainer pkg | 3 | `polyglot_score_pyrisk` | Flag unpinned/CVE/low-maintainer deps pre-merge |
| Big-bang major upgrade breaks build | Hard-to-bisect CI breakage | 7 | Upgrading all majors in one PR | 3 | `polyglot_plan_evopip_upgrades` | Isolate major bumps into gated topological waves |
| Rust worker binary unavailable | Runtime failure on Python-only host | 4 | Installed without Cargo build | 4 | Fallback router | Transparent 1:1 pure-Python fallback |

## Operational Boundaries & Non-Goals

- **Not a SAT / `libsolv` Package Installer:** Does not resolve or download binary wheels/tarballs; use **`prefix-dev/pixi`**, **`mamba`**, or **`astral-sh/uv`** for actual environment installation.
- **Not a Binary ABI Compatibility Checker:** Does not inspect `manylinux` / `musllinux` `glibc` symbols or CUDA shared libraries.

## Verification Strategy

- `pytest -q` (with `-W error` and Hypothesis property tests) validates drift detection, SPDX proofs, risk scoring, and Rust/Python parity.
- `ruff check .` (`line-length = 100`) and `mypy` enforce style and typing (`py.typed`).
- `conda-polyglot-lock benchmark` confirms deterministic worker throughput.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| Rust Core (`conda_polyglot_core`) | Optional | `#![forbid(unsafe_code)]` native acceleration |
| CLI (`conda-polyglot-lock`) | Supported | 8 deterministic subcommands |
| MCP (`conda-polyglot-lock-mcp`) | Supported | 7 stdio JSON-RPC 2.0 tools (`MCP 2026-07-28`) |

## Additional Implementation Notes

- **Zero External Network Calls:** Audits local manifest files and dependency graphs offline with zero registry queries or telemetry.
- **Apache-2.0 License:** Permissive open-source licensing (`LICENSE`, `NOTICE`).
- **Deterministic Outputs:** Identical manifests always produce identical drift diffs, license compliance proofs, risk scores, and upgrade waves.
- **Minimal Attack Surface:** Pure Python stdlib plus `#![forbid(unsafe_code)]` Rust eliminates heavy transitive solver dependencies.
- **Cross-Platform:** Executes identically on Linux, macOS, and Windows workstations and CI runners.
- **Typed Interfaces:** Ships `py.typed` for clean downstream integration.
- **Fast Cold Start:** Completes manifest translation and SPDX graph proofs in milliseconds.
- **Clear Architecture:** Separates manifest parsing (`manifests.py`), Rust core (`rust_core/`), CLI (`cli.py`), and MCP server (`mcp_server.py`).
- **Composable with Modern Lockers:** Pairs cleanly with `pixi.lock`, `conda-lock.yml`, `uv.lock`, and `PEP 751 pylock.toml` workflows.
- **Warning-Free Test Suite:** `pytest` runs with `-W error` so regressions fail immediately.
- **Interactive Lab:** Paired with browser demo at `https://skupriienko.github.io/#ai-lab`.
- **No Side Effects:** All audit and translation commands operate strictly read-only on caller manifests.
- **Supply-Chain Focus:** Surfaces unpinned ranges, missing signatures, and known CVEs before dependencies hit production.
- **Topological Safety:** Isolates major version upgrades into gated waves so regressions stay localized.
- **Modular Test Suite:** Unit, integration, and Hypothesis property tests live under `tests/`.
- **Strict Type Safety:** Passes `mypy` across Python 3.10–3.13 (`py.typed`).
- **Deterministic Outputs:** Repeated executions on identical manifests yield identical JSON reports.
- **Clean Subcommands:** `translate`, `drift`, `synthesize-conda`, `license-audit`, `risk-score`, `upgrade-plan`, `benchmark`, `mcp`.
- **Lightweight Container Fit:** Runs inside minimal Python 3.10+ CI images without Conda or `libsolv` installed.
- **Policy Flexibility:** Supports `permissive`, `weak-copyleft`, and `copyleft` SPDX license policies.
- **Zero Background Daemons:** Executes synchronously and exits cleanly with zero lingering processes.
- **Safe Local Operation:** Never downloads wheels, executes setup scripts, or mutates host environments.
- **Supply-Chain Visibility:** Surfaces unpinned ranges, missing signatures, low maintainer counts, and CVEs.
- **Rust Parity Guarantee:** `conda_polyglot_core` (`#![forbid(unsafe_code)]`) matches pure-Python fallback outputs.
- **Apache-2.0 License:** Permissive open-source licensing (`LICENSE`, `NOTICE`).
- **CI/CD Ready:** Plugs cleanly into GitHub Actions, GitLab CI, and pre-merge dependency gates.
- **Clear Non-Goals:** Delegates SAT/PubGrub resolution and binary ABI checks to `pixi`, `uv`, `mamba`, and `conda-lock`.
