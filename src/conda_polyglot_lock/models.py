"""Typed data models for conda-polyglot-lock."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class PolyglotPackage:
    """Normalized dependency record across Conda, Python, and Rust manifests."""

    name: str
    version: str = "*"
    ecosystem: str = "python"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LicenseNode:
    """SPDX package node for Kantian transitive license contamination proofs."""

    name: str
    license: str = "UNKNOWN"
    deps: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "license": self.license, "deps": list(self.deps)}


@dataclass(frozen=True)
class PyRiskDependency:
    """Supply-chain risk telemetry record for PyRisk scoring."""

    name: str
    maintainers_count: int = 1
    days_since_release: int = 0
    pinned: bool = True
    transitive_depth: int = 1
    has_install_hooks: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class UpgradeCandidate:
    """Dependency upgrade candidate for EvoPip topological wave planning."""

    name: str
    is_major: bool = False
    transitive_depth: int = 0
    deps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
