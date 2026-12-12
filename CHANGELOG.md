# Changelog

All notable changes to `conda-polyglot-lock` are documented in this file.

## [1.0.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.1] - 2026-12-08

- Relicensed to pure Apache-2.0 (`LICENSE`, `NOTICE`); removed `LICENSE-COMMERCIAL.md`, `license_guard.py`, `verify-license` CLI subcommand, and `polyglot_verify_license` MCP tool.
- Preserved `audit_kantian_licenses*` transitive SPDX dependency-graph auditing.
- Added runnable `examples/quickstart.py` and `docs/spec.md`.
- Updated `README.md` with pain-first framing, technical architecture reference, and non-goals.

## [1.0.0] - 2026-12-07

- Initial release with Pure Safe Rust worker, Python fallback, CLI, and MCP server.
