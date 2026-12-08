# conda-polyglot-lock Specification

## Scope
`conda-polyglot-lock` provides zero-dependency manifest translation, drift detection, transitive SPDX license compliance auditing, dependency supply-chain risk scoring, and topological upgrade wave planning across Conda (`environment.yml`), Python (`requirements.txt`, `pyproject.toml`), and Rust (`Cargo.toml`) ecosystems.

## Components
1. **Manifest Translator (`manifests.py`)**: Normalizes package specifications into `PolyglotPackage` records and translates between `requirements.txt`, `environment.yml`, `pyproject.toml`, and `json`.
2. **Drift Detector (`manifests.py`)**: Compares two manifests and reports `in_sync`, `only_in_left`, `only_in_right`, and `version_mismatches`.
3. **Kantian SPDX License Prover (`rust_core` / `conda_polyglot_core`)**: Evaluates transitive dependency graphs (`LicenseNode`) under `permissive`, `weak-copyleft`, or `copyleft` policies.
4. **PyRisk Scorer (`rust_core`)**: Computes deterministic supply-chain risk tiers (`LOW`, `MEDIUM`, `HIGH`) from maintainer count, staleness, signing status, CVE count, and unpinned specifiers.
5. **EvoPip Wave Planner (`rust_core`)**: Partitions `UpgradeCandidate` nodes into topological waves, isolating major version bumps into gated waves.

## Interfaces
- **CLI**: `conda-polyglot-lock` (`translate`, `drift`, `synthesize-conda`, `license-audit`, `risk-score`, `upgrade-plan`, `benchmark`, `mcp`).
- **MCP**: `conda-polyglot-lock-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`, 7 tools).

## Licensing
Pure Apache License 2.0 (`LICENSE`, `NOTICE`).
