# conda-polyglot-lock

Zero-dependency Conda/Python/Rust polyglot lockfile translator, drift detector, Kantian transitive SPDX license prover, PyRisk supply-chain risk scorer, and EvoPip topological upgrade wave planner with a Pure Safe Rust core (`#![forbid(unsafe_code)]`), CLI, and Stdio MCP server (`protocolVersion 2026-07-28`).

## Features

- **Polyglot Manifest Translator & Drift Detector**: Translate and compare `requirements.txt`, `environment.yml`, `pyproject.toml`, `Cargo.lock`, and `json`.
- **Kantian Transitive SPDX License Prover**: Detect transitive copyleft or unknown license contamination paths across dependency graphs.
- **PyRisk Supply-Chain Scorer**: Deterministic risk scoring (`LOW`, `MEDIUM`, `HIGH`) from maintainer count, staleness, pinning, depth, and install hooks.
- **EvoPip Topological Wave Planner**: Batches minor/patch upgrades while isolating major version bumps into dedicated verification waves.
- **Pure Safe Rust + Exact Python Parity**: `conda-polyglot-worker` (`#![forbid(unsafe_code)]`, 0 external crates) with automatic pure-Python fallback.

## CLI Usage

```bash
conda-polyglot-lock translate requirements.txt --from requirements.txt --to environment.yml
conda-polyglot-lock drift requirements.txt environment.yml
conda-polyglot-lock synthesize-conda numpy==2.1.0 scipy==1.14.0 --name ml-env
conda-polyglot-lock license-audit graph.json --policy permissive
conda-polyglot-lock risk-score deps.json
conda-polyglot-lock upgrade-plan candidates.json
conda-polyglot-lock verify-license
conda-polyglot-lock benchmark --iterations 200
conda-polyglot-lock mcp
```

## License

Open-Core Dual-Contour: Apache-2.0 (`LICENSE`) + Common Paper Commercial License (`LICENSE-COMMERCIAL.md`).
