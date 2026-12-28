# conda-polyglot-lock

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/conda-polyglot-lock/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/conda-polyglot-lock/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![Safe Rust](https://img.shields.io/badge/rust-%23!%5Bforbid(unsafe__code)%5D-orange.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-brightgreen.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)

Catch silent version drift and transitive GPL contamination across Conda, pip, and Cargo manifests before CI breaks — zero-dependency Python with a Pure Safe Rust acceleration core.

## The Problem
Polyglot Python, Conda, and Rust stacks drift silently between `environment.yml`, `requirements.txt`, `pyproject.toml`, and `Cargo.toml`. One unpinned transitive dependency pulls a copyleft license into a permissive build or diverges between local Conda and production pip. `conda-polyglot-lock` catches manifest drift, proves transitive SPDX compliance, scores supply-chain risk, and stages topological upgrade waves without pulling heavy solver dependencies into your runtime.

## Installation

```bash
pip install "git+https://github.com/skupriienko/conda-polyglot-lock.git"

# Optional: build the Pure Safe Rust acceleration worker
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Overview of this section for `conda-polyglot-lock`.

### CLI

Subcommands: `translate`, `drift`, `synthesize-conda`, `license-audit`, `risk-score`, `upgrade-plan`, `benchmark`, `mcp`.

```bash
conda-polyglot-lock --help
conda-polyglot-lock synthesize-conda numpy==2.1.0 scipy==1.14.0 --name ml-env
```

## Python API Quickstart

```python
from conda_polyglot_lock import LicenseNode, audit_kantian_licenses_raw

nodes = [
    LicenseNode("app", "Apache-2.0", ("numpy",)).to_dict(),
    LicenseNode("numpy", "BSD-3-Clause", ()).to_dict(),
]
report = audit_kantian_licenses_raw(nodes, policy="permissive")
print(report["compliant"])
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable example.

## MCP Server Configuration

Expose this toolkit over stdio JSON-RPC 2.0 (`MCP 2026-07-28`) via `conda-polyglot-lock-mcp`.

Available MCP tools: `polyglot_translate_manifest`, `polyglot_detect_drift`, `polyglot_synthesize_conda`, `polyglot_audit_kantian_licenses`, `polyglot_score_pyrisk`, `polyglot_plan_evopip_upgrades`, `polyglot_benchmark`.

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

## Technical Architecture & Specialist Reference

- **Manifest Translator & Drift Detector (`manifests.py`)**: Parses `requirements.txt`, `environment.yml`, `pyproject.toml`, and JSON into typed `PolyglotPackage` records, detects `only_in_left`, `only_in_right`, and `version_mismatches`, and synthesizes deterministic Conda environments.
- **Kantian Transitive SPDX License Prover (`rust_core` / `conda_polyglot_core`)**: Evaluates transitive dependency graphs (`LicenseNode`) against `permissive`, `weak-copyleft`, and `copyleft` policies in Pure Safe Rust (`#![forbid(unsafe_code)]`) with exact pure-Python fallback parity.
- **PyRisk Dependency Scorer (`rust_core`)**: Scores `PyRiskDependency` records on maintainer count, days since release, signature presence, known CVEs, and unpinned ranges.
- **EvoPip Wave Planner (`rust_core`)**: Groups `UpgradeCandidate` nodes into topological upgrade waves, isolating major version bumps into gated waves.

## Competitive Comparison Matrix

| Capability | `conda-polyglot-lock` | Heavyweight SaaS / Platform | Ad-Hoc Scripts | Manual Process |
| :--- | :--- | :--- | :--- | :--- |
| Deterministic local execution | Yes | Cloud-dependent | Fragile | N/A |
| Zero cloud lock-in | Yes | Vendor lock-in | Local only | N/A |
| CLI & MCP stdio integration | Built-in | REST API / plugins | Custom wrapper | None |
| Auditability & reproducibility | High (pure JSON I/O) | Opaque state | Variable | Low |
| Setup overhead | Minimal (`pip install -e .`) | High | Medium | None |

## When NOT to Use

- Do not use `conda-polyglot-lock` as a full SAT/libsolv package resolver; use `conda`, `mamba`, or `uv` for actual wheel/tarball resolution and installation.
- Do not rely on it for binary ABI compatibility checks across compiled C/CUDA extensions.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Licensed under **Apache-2.0**. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
