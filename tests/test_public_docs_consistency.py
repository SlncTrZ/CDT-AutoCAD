#!/usr/bin/env python3
"""Public documentation release identity and internal link safeguards."""

from __future__ import annotations

import ast
import re
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def _public_docs() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    return [
        ROOT / Path(raw.decode("utf-8"))
        for raw in result.stdout.split(b"\0")
        if raw
        and raw.lower().endswith((b".md", b".mdx", b".rst"))
        and not raw.startswith(b"_private/")
    ]


def test_release_document_matches_package_and_is_linked_from_readme():
    package = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = package["project"]["version"]
    assert re.fullmatch(r"0\.\d+\.\d+", version)
    release = ROOT / "docs" / "RELEASE_AND_DEPLOYMENT.md"
    assert release.is_file()
    text = release.read_text(encoding="utf-8")
    assert "`" + version + "`" in text
    assert f"v.{version}" in text
    assert "rollback" in text.lower()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "docs/RELEASE_AND_DEPLOYMENT.md" in readme


def test_public_markdown_local_links_point_to_files():
    missing = []
    for file in _public_docs():
        if not file.is_file():
            continue
        text = file.read_text(encoding="utf-8")
        for match in LINK.finditer(text):
            target = match.group(1).split("#", 1)[0].split("?", 1)[0]
            if not target or target.startswith(("/", "#", "https:", "http:", "mailto:", "data:")):
                continue
            target = target.strip("<>").replace("%20", " ")
            if not (file.parent / target).exists():
                missing.append((str(file.relative_to(ROOT)), target))
    assert not missing, missing[:20]


def test_current_autocad_operator_docs_do_not_present_rc_as_current():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    runbook = (ROOT / "docs/OPERATIONS_RUNBOOK.md").read_text(encoding="utf-8")
    acceptance = (ROOT / "docs/LIVE_ACCEPTANCE.md").read_text(encoding="utf-8")
    assert f"Current released source: `{version}" in runbook
    assert f"Current released source identity: `{version}" in acceptance
    assert "operating as an **RC/preview" not in runbook


def test_tool_guide_header_matches_package_version():
    package = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = package["project"]["version"]
    guide = (ROOT / "docs" / "TOOL_GUIDE.md").read_text(encoding="utf-8")
    header = next(line for line in guide.splitlines() if line.startswith("> Contract:"))
    assert f"Provider: `{version}`" in header


def test_semantic_state_protocol_matches_package_version():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    protocol = (ROOT / "docs" / "SEMANTIC_STATE_PROTOCOL.md").read_text(encoding="utf-8")
    match = re.search(
        r"the current source identity is `(?P<version>[^`]+) / autocad-generic-v1 /",
        protocol,
    )
    assert match is not None, "current source identity line missing from SEMANTIC_STATE_PROTOCOL.md"
    assert match.group("version") == version


def test_readme_quickstart_does_not_reference_unpublished_package():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "uvx cdt-autocad-provider" not in readme
    assert "cdt-autocad.exe" in readme


def test_tool_guide_names_every_public_tool():
    server = (ROOT / "src" / "cdt_autocad" / "server.py").read_text(encoding="utf-8")
    tree = ast.parse(server)
    descriptions = None
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "_TOOL_DESCRIPTIONS"
        ):
            descriptions = ast.literal_eval(node.value)
    assert descriptions, "_TOOL_DESCRIPTIONS literal not found in server.py"
    guide = (ROOT / "docs" / "TOOL_GUIDE.md").read_text(encoding="utf-8")
    missing = [
        name
        for name in descriptions
        if f"`{name}`" not in guide and f"`{name}(" not in guide
    ]
    assert not missing, missing


def test_native_bridge_version_has_one_source_of_truth():
    bridge = (
        ROOT / "native" / "CDT.AutoCAD.Bridge" / "BridgeConstants.cs"
    ).read_text(encoding="utf-8")
    match = re.search(r'BridgeVersion = "(?P<version>[^"]+)"', bridge)
    assert match is not None
    version = match.group("version")
    csproj = (
        ROOT / "native" / "CDT.AutoCAD.Bridge" / "CDT.AutoCAD.Bridge.csproj"
    ).read_text(encoding="utf-8")
    assert f"<Version>{version}</Version>" in csproj
    runbook = (ROOT / "docs" / "OPERATIONS_RUNBOOK.md").read_text(encoding="utf-8")
    assert version in runbook


def test_security_and_support_match_package_version():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert f"| `{version}` | Current published stable release" in security
    support = (ROOT / "SUPPORT.md").read_text(encoding="utf-8")
    assert f"current package `{version}`" in support
