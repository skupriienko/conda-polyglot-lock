"""Polyglot manifest translator, drift detector, and Conda environment synthesizer."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

_REQ_RE = re.compile(r"^\s*([A-Za-z0-9_.\-]+)\s*(?:([=<>!~]+)\s*([^\s;#]+))?")
_TOML_DEP_RE = re.compile(r'^"([^"]+)"\s*,?$')
_YAML_DEP_RE = re.compile(r"^\s*-\s+([A-Za-z0-9_.\-]+)\s*(?:([=<>!~]+)\s*([^\s#]+))?")


def _norm_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.strip().lower())


def parse_manifest(fmt: str, content: str) -> dict[str, str]:
    """Parse ``requirements.txt``, ``environment.yml``, ``pyproject.toml``, ``cargo.lock``, or ``json``."""
    kind = fmt.strip().lower()
    pkgs: dict[str, str] = {}

    if kind in {"json", "conda-lock.json"}:
        raw = json.loads(content)
        items = raw.get("packages", raw) if isinstance(raw, dict) else raw
        if isinstance(items, dict):
            for k, v in items.items():
                pkgs[_norm_name(str(k))] = str(v)
        elif isinstance(items, list):
            for entry in items:
                if isinstance(entry, dict) and entry.get("name"):
                    pkgs[_norm_name(str(entry["name"]))] = str(entry.get("version", "*"))
        return dict(sorted(pkgs.items()))

    if kind in {"requirements", "requirements.txt"}:
        for line in content.splitlines():
            stripped = line.split("#", 1)[0].strip()
            if not stripped or stripped.startswith("-"):
                continue
            m = _REQ_RE.match(stripped)
            if m:
                ver = m.group(3) or "*"
                pkgs[_norm_name(m.group(1))] = ver
        return dict(sorted(pkgs.items()))

    if kind in {"environment.yml", "conda", "yaml"}:
        in_deps = False
        for line in content.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("dependencies:"):
                in_deps = True
                continue
            if in_deps and not line.startswith((" ", "\t", "-")):
                in_deps = False
            if in_deps and stripped.startswith("- "):
                if stripped == "- pip:":
                    continue
                m = _YAML_DEP_RE.match(line)
                if m:
                    pkgs[_norm_name(m.group(1))] = m.group(3) or "*"
        return dict(sorted(pkgs.items()))

    if kind in {"pyproject.toml", "pyproject"}:
        in_deps = False
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("dependencies") and "[" in stripped:
                in_deps = True
                inline = stripped.split("[", 1)[1]
                if "]" in inline:
                    in_deps = False
                    inline = inline.split("]", 1)[0]
                for part in inline.split(","):
                    part = part.strip().strip('"').strip("'")
                    if part:
                        m = _REQ_RE.match(part)
                        if m:
                            pkgs[_norm_name(m.group(1))] = m.group(3) or "*"
                continue
            if in_deps:
                if "]" in stripped:
                    in_deps = False
                m_dep = _TOML_DEP_RE.match(stripped.rstrip("]"))
                spec = m_dep.group(1) if m_dep else stripped.strip("\",'")
                if spec:
                    m = _REQ_RE.match(spec)
                    if m:
                        pkgs[_norm_name(m.group(1))] = m.group(3) or "*"
        return dict(sorted(pkgs.items()))

    if kind in {"cargo.lock", "cargo"}:
        curr_name: str | None = None
        for line in content.splitlines():
            stripped = line.strip()
            if stripped == "[[package]]":
                curr_name = None
            elif stripped.startswith("name = "):
                curr_name = stripped.split("=", 1)[1].strip().strip('"')
            elif stripped.startswith("version = ") and curr_name:
                pkgs[_norm_name(curr_name)] = stripped.split("=", 1)[1].strip().strip('"')
                curr_name = None
        return dict(sorted(pkgs.items()))

    raise ValueError(f"Unsupported manifest format: {fmt!r}")


def translate_manifest(source_format: str, target_format: str, content: str) -> dict[str, Any]:
    """Translate a dependency manifest from ``source_format`` to ``target_format``."""
    pkgs = parse_manifest(source_format, content)
    tgt = target_format.strip().lower()

    if tgt in {"requirements", "requirements.txt"}:
        lines = [f"{name}=={ver}" if ver != "*" else name for name, ver in pkgs.items()]
        rendered = "\n".join(lines) + ("\n" if lines else "")
    elif tgt in {"environment.yml", "conda", "yaml"}:
        rendered = synthesize_conda_env([{"name": n, "version": v} for n, v in pkgs.items()])[
            "yaml"
        ]
    elif tgt in {"pyproject.toml", "pyproject"}:
        deps_lines = [
            f'    "{name}=={ver}",' if ver != "*" else f'    "{name}",'
            for name, ver in pkgs.items()
        ]
        rendered = "dependencies = [\n" + "\n".join(deps_lines) + "\n]\n"
    elif tgt in {"json", "conda-lock.json"}:
        rendered = json.dumps({"packages": pkgs}, indent=2) + "\n"
    else:
        raise ValueError(f"Unsupported target format: {target_format!r}")

    return {
        "source_format": source_format,
        "target_format": target_format,
        "package_count": len(pkgs),
        "packages": pkgs,
        "rendered": rendered,
    }


def detect_drift(
    left_format: str,
    left_content: str,
    right_format: str,
    right_content: str,
) -> dict[str, Any]:
    """Detect package presence and version drift between two polyglot manifests."""
    left = parse_manifest(left_format, left_content)
    right = parse_manifest(right_format, right_content)

    only_left = sorted(set(left) - set(right))
    only_right = sorted(set(right) - set(left))
    mismatches = [
        {"name": name, "left_version": left[name], "right_version": right[name]}
        for name in sorted(set(left) & set(right))
        if left[name] != right[name]
    ]
    in_sync = not only_left and not only_right and not mismatches
    return {
        "in_sync": in_sync,
        "left_count": len(left),
        "right_count": len(right),
        "only_in_left": only_left,
        "only_in_right": only_right,
        "version_mismatches": mismatches,
    }


def synthesize_conda_env(
    packages: Sequence[Mapping[str, str] | str],
    *,
    name: str = "polyglot-env",
    channels: Sequence[str] = ("conda-forge",),
) -> dict[str, Any]:
    """Synthesize a deterministic ``environment.yml`` from package specifications."""
    norm_pkgs: list[tuple[str, str]] = []
    for item in packages:
        if isinstance(item, str):
            m = _REQ_RE.match(item.strip())
            if m:
                norm_pkgs.append((_norm_name(m.group(1)), m.group(3) or "*"))
        else:
            pkg_name = str(item.get("name", "")).strip()
            if pkg_name:
                norm_pkgs.append(
                    (_norm_name(pkg_name), str(item.get("version", "*")).strip() or "*")
                )

    norm_pkgs.sort(key=lambda pair: pair[0])
    ch_list = [str(c).strip() for c in channels if str(c).strip()] or ["conda-forge"]
    lines = [f"name: {name}", "channels:"]
    for ch in ch_list:
        lines.append(f"  - {ch}")
    lines.append("dependencies:")
    for pkg_name, ver in norm_pkgs:
        lines.append(f"  - {pkg_name}={ver}" if ver != "*" else f"  - {pkg_name}")
    yaml_text = "\n".join(lines) + "\n"
    return {
        "name": name,
        "channels": ch_list,
        "package_count": len(norm_pkgs),
        "packages": [{"name": n, "version": v} for n, v in norm_pkgs],
        "yaml": yaml_text,
    }
