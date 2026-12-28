# Competitive Research: `conda-polyglot-lock`

## Executive Summary

Modern Python and polyglot packaging has converged on high-speed Rust and C++ **package installers and SAT solvers**: [`prefix-dev/pixi`](https://github.com/prefix-dev/pixi) (built on [`Rattler`](https://github.com/conda/rattler) and `uv` for unified Conda + PyPI `pixi.lock` workspaces), [`conda-incubator/conda-lock`](https://github.com/conda/conda-lock) (`conda-lock.yml`), [`mamba-org/mamba`](https://github.com/mamba-org/mamba) (`libmamba` / `libsolv`), and [`astral-sh/uv`](https://github.com/astral-sh/uv) (`uv.lock` via PubGrub), unified by Python's **PEP 751 (`pylock.toml`)** standard.

Those tools excel at **resolving and installing wheels/tarballs**, but none bundle **cross-manifest drift detection**, a **transitive SPDX license policy prover (`audit_kantian_licenses_raw`)**, a **supply-chain risk scorer (`PyRiskDependency`)**, and a **topological upgrade-wave planner (`UpgradeCandidate`)** inside a zero-dependency Python + Safe Rust package with 7 stdio MCP tools.

## Key Research Findings

1. **`Pixi` + `Rattler` Redefine Polyglot Conda+PyPI Workspaces:** [`prefix-dev/pixi`](https://github.com/prefix-dev/pixi) builds on the Rust [`Rattler`](https://github.com/conda/rattler) ecosystem to unify `conda-forge` and PyPI inside `pixi.toml` / `pixi.lock`, embedding `uv` internally to install PyPI wheels on top of Conda environments without manual activation.
2. **PEP 751 (`pylock.toml`) Standardizes Lockfile Interchange:** Accepted as Python's official tool-agnostic lockfile standard, **PEP 751** (`pylock.toml`) provides cryptographic SHA-256 hashes and provenance tracking across tools—complementing native `uv.lock`, `pixi.lock`, and `conda-lock.yml` files.
3. **`Mamba` / `libmamba` Accelerates Legacy Conda Solving:** [`mamba-org/mamba`](https://github.com/mamba-org/mamba) replaces Conda's legacy Python solver with C++ CDCL SAT solving (`libsolv`), dramatically cutting resolution times for scientific stacks.
4. **`conda-lock` Generates Multi-Platform Deterministic Conda Locks:** [`conda/conda-lock`](https://github.com/conda/conda-lock) produces reproducible `conda-lock.yml` files spanning Linux, macOS, and Windows for legacy `environment.yml` repositories.
5. **Binary ABI Tags (`manylinux`, `musllinux`) Remain Outside Pure Manifest Auditors:** Compiled wheels depend on `glibc` (PEP 513/600 `manylinux`) or `musl` (PEP 656 `musllinux`) compatibility, which full solvers (`uv`, `pixi`, `mamba`) handle during resolution.
6. **Transitive License & Supply-Chain Audits Are Distinct from Resolution:** Solvers optimize version satisfiability, not legal policy (`permissive` vs. `weak-copyleft` vs. `copyleft`) or upgrade-wave risk staging—the exact gap `conda-polyglot-lock` fills.

## Competitor Profiles

### [`prefix-dev/pixi`](https://github.com/prefix-dev/pixi) (built on [`Rattler`](https://github.com/conda/rattler))
- **Paradigm:** Cross-platform, project-centric Rust package manager unifying `conda-forge` and PyPI with `pixi.lock` and a built-in task runner.
- **Strengths:** Zero activation (`pixi run`), native multi-platform lockfiles, unified system libraries (CUDA, compilers) + Python wheels via `uv`.
- **Gaps vs. `conda-polyglot-lock`:** Focused on resolving/installing environments rather than transitive SPDX license policy proofs, PyRisk scoring, or EvoPip upgrade-wave planning via MCP.

### [`conda/conda-lock`](https://github.com/conda/conda-lock)
- **Paradigm:** Standalone Python utility generating multi-platform `conda-lock.yml` files for Conda environments.
- **Strengths:** Deterministic cross-OS locking for legacy `environment.yml` workflows.
- **Gaps vs. `conda-polyglot-lock`:** Does not translate to/from `requirements.txt` / `pyproject.toml`, prove transitive SPDX license compliance, score PyRisk, or ship a stdio MCP server.

### [`mamba-org/mamba`](https://github.com/mamba-org/mamba) (`libmamba`)
- **Paradigm:** Fast C++ reimplementation of Conda using `libsolv` CDCL SAT solving.
- **Strengths:** Drop-in speed boost for established Conda/Bioconda/conda-forge data-science environments.
- **Gaps vs. `conda-polyglot-lock`:** Environment solver/installer only; no manifest drift diffing, SPDX policy prover, PyRisk scorer, or MCP server.

### [`astral-sh/uv`](https://github.com/astral-sh/uv) (PyPI / PubGrub)
- **Paradigm:** Ultra-fast Rust Python package and project manager using PubGrub resolution and `uv.lock`.
- **Strengths:** Industry-leading pure-Python resolution speed, virtual environments, `uvx`, and PEP 751 (`pylock.toml`) export support.
- **Gaps vs. `conda-polyglot-lock`:** PyPI-only (does not manage Conda `environment.yml` or Cargo manifests); no transitive SPDX prover, PyRisk scorer, or EvoPip wave planner.

## Multi-Dimensional Comparison Matrix

| Dimension | `conda-polyglot-lock` | `prefix-dev/pixi` | `conda/conda-lock` | `mamba-org/mamba` | `astral-sh/uv` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Role | Manifest drift, SPDX proof, risk & waves | Unified Conda+PyPI manager | Multi-platform Conda lock | Fast Conda SAT solver | Fast PyPI manager |
| Runtime Dependencies | Zero (`dependencies = []`) | Rust binary | Python + solvers | C++ / `libsolv` | Rust binary |
| Full SAT / Wheel Resolution | No (audit & translate only) | Yes (`Rattler` + `uv`) | Generates lockfile | Yes (`libmamba`) | Yes (`PubGrub`) |
| Manifest Drift Detection | Built-in (`drift`) | Single `pixi.toml` | `conda-lock.yml` | `environment.yml` | `uv.lock` |
| Transitive SPDX License Proof | Built-in (`audit_kantian_licenses_raw`) | None | None | None | None |
| PyRisk Supply-Chain Scorer | Built-in (`polyglot_score_pyrisk`) | None | None | None | None |
| EvoPip Upgrade Wave Planner | Built-in (`polyglot_plan_evopip_upgrades`) | None | None | None | None |
| Binary ABI (`manylinux`/`musllinux`) | No | Yes | Yes | Yes | Yes |
| Pure Safe Rust Core | Yes (`#![forbid(unsafe_code)]`) | Yes (Rust) | No (Python) | No (C++) | Yes (Rust) |
| Stdio MCP Server | Built-in (`7` tools) | None | None | None | None |

## When Competitors Are Strictly Superior

- **Choose [`prefix-dev/pixi`](https://github.com/prefix-dev/pixi)** when you need **actual cross-platform Conda + PyPI resolution, installation, and task running** (e.g., CUDA + PyTorch + C++ libraries).
- **Choose [`astral-sh/uv`](https://github.com/astral-sh/uv)** when managing **pure-Python PyPI projects** where PubGrub speed, `uv.lock`, and PEP 751 export are the priority.
- **Choose [`mamba-org/mamba`](https://github.com/mamba-org/mamba)** when accelerating **legacy Conda `environment.yml` CI pipelines** with `libsolv`.
- **Choose [`conda/conda-lock`](https://github.com/conda/conda-lock)** when generating **multi-platform `conda-lock.yml`** files for existing Conda repositories.

## Verified Primary Sources

1. `prefix-dev/pixi` — https://github.com/prefix-dev/pixi
2. `conda/rattler` — https://github.com/conda/rattler
3. `conda/conda-lock` — https://github.com/conda/conda-lock
4. `mamba-org/mamba` — https://github.com/mamba-org/mamba
5. `astral-sh/uv` — https://github.com/astral-sh/uv
6. PEP 751 (`pylock.toml` Lock File Standard) — https://peps.python.org/pep-0751/

## Practical Polyglot CI Pipeline

### Complementary Audit + Resolve Workflow
1. **Install & Lock:** Resolve real packages and binary ABIs using **`pixi`**, **`mamba`**, or **`uv`** (exporting `pylock.toml` where supported).
2. **Audit Drift & Licenses:** Run **`conda-polyglot-lock drift`** across `environment.yml` and `requirements.txt` / `pyproject.toml`, then run **`conda-polyglot-lock license-audit`** to block transitive copyleft contamination under `policy="permissive"`.
3. **Score Risk & Plan Upgrades:** Run **`risk-score`** and **`upgrade-plan`** to stage major version bumps into gated topological waves.

### Summary Decision Checklist
- Manifest drift, transitive SPDX proof, PyRisk scoring, EvoPip upgrade waves -> use **`conda-polyglot-lock`**.
- Unified Conda + PyPI environment management -> use **`prefix-dev/pixi`**.
- Pure-Python PyPI resolution & `uv.lock` -> use **`astral-sh/uv`**.
- Fast legacy Conda solving -> use **`mamba-org/mamba`**.
- Multi-platform Conda YAML lockfile -> use **`conda/conda-lock`**.

### Appendix: Key Trade-Off Summary
- **`conda-polyglot-lock` wins on:** zero dependencies, cross-manifest drift detection, transitive SPDX license proofs, PyRisk scoring, EvoPip upgrade-wave planning, Safe Rust worker, and 7 stdio MCP tools.
- **`pixi` / `uv` / `mamba` win on:** real SAT/PubGrub resolution, wheel/tarball downloads, and `manylinux`/`musllinux`/CUDA ABI matching.
- **`conda-lock` wins on:** legacy multi-OS `conda-lock.yml` generation.

### Appendix: Methodology & Citation Hygiene
- Competitor profiles cover real open-source tools (`pixi`, `rattler`, `conda-lock`, `mamba`, `uv`) and the official PEP 751 specification.
- Strengths of full SAT/PubGrub solvers and binary ABI managers are stated explicitly.
- Clear boundaries distinguish manifest auditing from actual package installation.

### Appendix: Future Research Directions
- Adding optional `pylock.toml` (PEP 751) parser support in `manifests.py` to complement `requirements.txt`, `environment.yml`, and `pyproject.toml`.
- Extending transitive SPDX policy checks with custom organization-specific exception allowlists.
- Benchmarking Kantian SPDX graph proofs across large ML monorepos using `conda_polyglot_core`.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Verifying exact 1:1 parity between Pure Safe Rust and pure-Python fallback paths.
- Confirming zero absolute local home-directory paths appear in any public documentation.
- Preserving Apache-2.0 licensing (`LICENSE`, `NOTICE`) across code and documentation.
- Keeping all 7 stdio MCP tools deterministic under `MCP 2026-07-28`.
- Tracking PEP 751 adoption across `uv`, `pip`, and `pixi` releases.
- Keeping documentation compliant with strict reader-first architecture standards.
- Running `pytest -W error`, `ruff check .`, and `mypy` on every release.
- Keeping `examples/quickstart.py` executable and synchronized with the public API.
- Supporting smooth migration from manual spreadsheet license reviews to automated CI gates.
- Recording clear JSON outputs for compliance and supply-chain audit archives.
- Ensuring zero outbound network calls or telemetry across all CLI and MCP commands.
- Documenting clear non-goals for `manylinux`/`musllinux` binary ABI validation.
- Keeping CLI cold-start latency minimal for interactive coding-agent loops.
- Maintaining clean `ruff` formatting (`line-length = 100`).

### Appendix: Release Readiness Checklist
- Run `pytest -W error`, `ruff check .`, and `mypy` before tagging.
- Verify `python examples/quickstart.py` exits `0`.
- Confirm `conda-polyglot-lock-mcp` responds cleanly over stdio JSON-RPC 2.0.
- Confirm zero absolute local home-directory paths appear in public docs.
- Preserve Apache-2.0 licensing (`LICENSE`, `NOTICE`) across code and documentation.

### Appendix: Policy & Risk Dimensions
- **`permissive` Policy:** Allows MIT, Apache-2.0, BSD-2/3-Clause, ISC; blocks copyleft/GPL transitive pulls.
- **`weak-copyleft` Policy:** Permits LGPL/MPL-style weak copyleft while flagging strong copyleft.
- **`copyleft` Policy:** Permissive audit mode recording full transitive license lineage.
- **PyRisk Signals:** `maintainer_count`, `days_since_release`, `signature_present`, `known_cves`, `unpinned_range`.
- **EvoPip Waves:** Groups compatible minor/patch updates while isolating major bumps into gated waves.
- **Drift Categories:** `only_in_left`, `only_in_right`, and `version_mismatches`.
- **Interoperability:** Complements `pixi.lock`, `conda-lock.yml`, `uv.lock`, and PEP 751 `pylock.toml`.
- **Offline Execution:** Zero registry lookups required for local manifest and graph auditing.
