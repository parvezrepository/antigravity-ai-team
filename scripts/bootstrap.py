#!/usr/bin/env python3
"""Bootstrap Antigravity skills, plugins, rules, and MCP servers from upstream GitHub repos."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


def run_git(args: list[str], cwd: Path | None = None) -> None:
    """Run a git command, raising a descriptive error on failure."""
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")


def copy_tree_clean(src: Path, dst: Path) -> None:
    """Copy a directory tree, skipping any nested .git metadata."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store", "Thumbs.db"),
    )


def rename_frontmatter_name(skill_md: Path, new_name: str) -> None:
    """Update the YAML frontmatter name field in SKILL.md."""
    text = skill_md.read_text(encoding="utf-8")
    updated = re.sub(r"(?m)^name:\s*.*$", f"name: {new_name}", text, count=1)
    skill_md.write_text(updated, encoding="utf-8")


def make_scripts_executable(root: Path) -> None:
    """Ensure shell scripts and known CLI helpers are executable on POSIX systems."""
    if platform.system() == "Windows":
        return
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix == ".sh" or (path.parent.name == "scripts" and path.name == "impeccable"):
            mode = path.stat().st_mode
            path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def sparse_clone(repo: str, sparse_paths: list[str], extra_files: list[str], dest: Path) -> None:
    """Perform a fast treeless shallow sparse-checkout of only needed paths."""
    url = f"https://github.com/{repo}.git"
    run_git(["clone", "--depth", "1", "--filter=blob:none", "--no-checkout", url, str(dest)])
    if sparse_paths:
        # Use non-cone mode if extra root files are also needed alongside folders
        if extra_files:
            run_git(["sparse-checkout", "init", "--no-cone"], cwd=dest)
            patterns = [f"/{p}/**" for p in sparse_paths] + [f"/{f}" for f in extra_files]
            run_git(["sparse-checkout", "set", *patterns], cwd=dest)
        else:
            run_git(["sparse-checkout", "init", "--cone"], cwd=dest)
            run_git(["sparse-checkout", "set", *sparse_paths], cwd=dest)
    run_git(["checkout", "HEAD"], cwd=dest)


def install_skills_from_repo(entry: dict, skills_dest: Path, work_dir: Path) -> list[str]:
    """Clone a repo sparsely and copy its mapped skills into skills_dest."""
    repo = entry["repo"]
    slug = repo.replace("/", "__")
    repo_dir = work_dir / slug
    print(f"[+] Fetching {repo}...")
    sparse_clone(
        repo,
        entry.get("sparse_paths", []),
        entry.get("extra_files", []),
        repo_dir,
    )

    installed: list[str] = []
    shared_dir = repo_dir / "shared"
    mode_registry = repo_dir / "MODE_REGISTRY.md"

    for mapping in entry.get("mappings", []):
        if "src_root" in mapping:
            src_root = repo_dir / mapping["src_root"]
            if not src_root.is_dir():
                continue
            include = set(mapping.get("include", []))
            exclude = set(mapping.get("exclude", []))
            for item in sorted(src_root.iterdir()):
                if not item.is_dir():
                    continue
                if include and item.name not in include:
                    continue
                if item.name in exclude:
                    continue
                if not (item / "SKILL.md").is_file():
                    continue
                target_dir = skills_dest / item.name
                copy_tree_clean(item, target_dir)
                installed.append(item.name)
        elif "src" in mapping:
            src_dir = repo_dir / mapping["src"]
            name = mapping.get("name") or src_dir.name
            if not (src_dir / "SKILL.md").is_file():
                continue
            target_dir = skills_dest / name
            copy_tree_clean(src_dir, target_dir)

            if mapping.get("rename_frontmatter"):
                rename_frontmatter_name(target_dir / "SKILL.md", name)

            if mapping.get("sync_shared"):
                if shared_dir.is_dir():
                    copy_tree_clean(shared_dir, target_dir / "shared")
                if mode_registry.is_file():
                    shutil.copy2(mode_registry, target_dir / "MODE_REGISTRY.md")

            installed.append(name)

    return installed


def install_plugin(entry: dict, plugins_dest: Path, work_dir: Path) -> str:
    """Install a full Antigravity plugin cleanly without nested .git metadata."""
    repo = entry["repo"]
    name = entry["name"]
    repo_dir = work_dir / f"plugin_{name}"
    print(f"[+] Installing plugin {name} ({repo})...")
    run_git(["clone", "--depth", "1", f"https://github.com/{repo}.git", str(repo_dir)])
    copy_tree_clean(repo_dir, plugins_dest / name)
    return name


def merge_mcp_config(src_mcp: Path, dst_mcp: Path, timestamp: str) -> None:
    """Merge mcpServers entries into destination mcp_config.json safely."""
    src_data = json.loads(src_mcp.read_text(encoding="utf-8-sig"))
    dst_data: dict = {"mcpServers": {}}
    if dst_mcp.is_file():
        shutil.copy2(dst_mcp, dst_mcp.with_name(f"mcp_config.json.bak.{timestamp}"))
        try:
            loaded = json.loads(dst_mcp.read_text(encoding="utf-8-sig"))
            if isinstance(loaded, dict):
                dst_data = loaded
        except json.JSONDecodeError:
            pass

    if not isinstance(dst_data.get("mcpServers"), dict):
        dst_data["mcpServers"] = {}

    for key, value in src_data.get("mcpServers", {}).items():
        dst_data["mcpServers"][key] = value

    dst_mcp.write_text(json.dumps(dst_data, indent=2) + "\n", encoding="utf-8")


def install_text_config(src: Path, dst: Path, timestamp: str) -> None:
    """Copy a Markdown config file, backing up existing destination and adapting OS paths."""
    if dst.is_file():
        shutil.copy2(dst, dst.with_name(f"{dst.name}.bak.{timestamp}"))
    content = src.read_text(encoding="utf-8")
    if platform.system() == "Windows":
        content = content.replace("~/.gemini/", "%USERPROFILE%\\.gemini\\")
    dst.write_text(content, encoding="utf-8")


def check_prerequisites() -> None:
    """Report availability of optional runtime tools."""
    print("\n=== Prerequisites Check ===")
    for tool, purpose in [
        ("node", "context7 & chrome-devtools MCP"),
        ("npx", "MCP stdio runner"),
        ("python3" if platform.system() != "Windows" else "python", "ui-ux-pro-max scripts"),
    ]:
        found = shutil.which(tool)
        status = f"[OK] {found}" if found else "[MISSING] install for full functionality"
        print(f"  {tool:10s}: {status} ({purpose})")

    if platform.system() != "Windows":
        chrome = any(shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser"))
        print(f"  {'chrome':10s}: {'[OK]' if chrome else '[MISSING]'} (needed for chrome-devtools MCP)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap Antigravity skills, plugins, and MCP config.")
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.home() / ".gemini",
        help="Target .gemini directory (defaults to ~/.gemini)",
    )
    parser.add_argument(
        "--skip-configs",
        action="store_true",
        help="Skip copying GEMINI.md, SKILLS_CHEATSHEET.md, and mcp_config.json",
    )
    args = parser.parse_args()

    if not shutil.which("git"):
        print("Error: git is required and was not found in PATH.", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    manifest = json.loads((repo_root / "skills-manifest.json").read_text(encoding="utf-8"))

    gemini_root: Path = args.target.expanduser().resolve()
    config_dir = gemini_root / "config"
    skills_dest = config_dir / "skills"
    plugins_dest = config_dir / "plugins"
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    for d in (gemini_root, config_dir, skills_dest, plugins_dest):
        d.mkdir(parents=True, exist_ok=True)

    print(f"Target Antigravity directory: {gemini_root}\n")

    all_installed: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ag_bootstrap_") as tmp:
        work_dir = Path(tmp)
        for repo_entry in manifest.get("skills_repos", []):
            installed = install_skills_from_repo(repo_entry, skills_dest, work_dir)
            all_installed.extend(installed)

        for plugin_entry in manifest.get("plugins", []):
            install_plugin(plugin_entry, plugins_dest, work_dir)

    make_scripts_executable(skills_dest)

    if not args.skip_configs:
        install_text_config(repo_root / "GEMINI.md", gemini_root / "GEMINI.md", timestamp)
        install_text_config(repo_root / "SKILLS_CHEATSHEET.md", gemini_root / "SKILLS_CHEATSHEET.md", timestamp)
        merge_mcp_config(repo_root / "mcp_config.json", config_dir / "mcp_config.json", timestamp)
        print("\n[OK] Installed GEMINI.md, SKILLS_CHEATSHEET.md, and merged mcp_config.json")

    check_prerequisites()
    print(f"\nDone! Installed {len(all_installed)} skills and {len(manifest.get('plugins', []))} plugin(s) into {gemini_root}.")
    print("Restart Antigravity or open a new chat session to activate everything.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
