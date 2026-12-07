# conda-polyglot-lock

[![CI](https://github.com/skupriienko/conda-polyglot-lock/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/conda-polyglot-lock/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Safe Rust](https://img.shields.io/badge/rust-%23!%5Bforbid(unsafe__code)%5D-orange.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

Zero-dependency Conda, Python, and Rust polyglot lockfile translator, drift detector, Kantian transitive SPDX license prover, PyRisk scorer, and EvoPip wave planner.

## Why It Exists

Modern polyglot data-science and systems stacks drift silently across `conda-lock.yml`, `pyproject.toml`, `requirements.txt`, and `Cargo.toml`. `conda-polyglot-lock` eliminates multi-manifest blind spots without pulling heavy solver dependencies into your runtime.

## First-Principles Architecture

- **Manifest Translator & Drift Detector (`manifests.py`)**: Parses Conda, pip, and Cargo manifests into typed `PolyglotPackage` records, detects version/channel drift, and synthesizes reproducible Conda environments.
- **Kantian Transitive SPDX License Prover (`rust_core` / `conda_polyglot_core`)**: Evaluates transitive dependency graphs for license compatibility and copyleft contagion in Pure Safe Rust with exact pure-Python fallback parity.
- **PyRisk Dependency Scorer**: Scores dependency trees (`PyRiskDependency`) for supply-chain exposure, unpinned ranges, and maintenance risk.
- **EvoPip Wave Planner**: Groups `UpgradeCandidate` nodes into conflict-free topological upgrade waves.
- **Commercial License Guard (`license_guard.py`)**: Offline/online HMAC-SHA256 verification for enterprise deployments.

## Installation

```bash
pip install "git+https://github.com/skupriienko/conda-polyglot-lock.git"

# Optional: build the Pure Safe Rust acceleration worker
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

Available subcommands: `benchmark`, `drift`, `license-audit`, `mcp`, `risk-score`, `synthesize-conda`, `translate`, `upgrade-plan`, `verify-license`

```bash
conda-polyglot-lock --help
conda-polyglot-lock translate --help
```

## Python API Quickstart

```python
from conda_polyglot_lock import PolyglotPackage, detect_drift, audit_kantian_licenses_raw

report = audit_kantian_licenses_raw({"packages": [{"name": "numpy", "license": "BSD-3-Clause", "deps": []}]})
print(report)
```

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `conda-polyglot-lock-mcp`.

Available MCP tools: `polyglot_translate_manifest`, `polyglot_detect_drift`, `polyglot_synthesize_conda`, `polyglot_audit_kantian_licenses`, `polyglot_score_pyrisk`, `polyglot_plan_evopip_upgrades`, `polyglot_benchmark`

```json
{
  "mcpServers": {
    "conda-polyglot-lock": {
      "command": "conda-polyglot-lock-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and Community Seed use (free for organizations with `<200` employees and `<$10M` annual revenue). See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
