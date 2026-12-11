"""Build plugins/goldsky, the Claude plugin that Anthropic's directory and
.claude-plugin/marketplace.json install.

The directory refuses anything but Markdown, text, JSON, YAML and images from
organizations that aren't Verified, so the build copies the canonical skills,
commands and agents without their scripts and lays claude-directory/ over them.

Usage:
  npm --prefix tools run build:claude              # rewrite plugins/goldsky
  npm --prefix tools run build:claude -- --check   # fail if plugins/goldsky is stale
"""

import filecmp
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "plugins" / "goldsky"
OVERLAY = ROOT / "claude-directory"
SOURCES = ["skills", "agents", "commands", "LICENSE"]
ICON = ".claude-plugin/icon.png"
SKIP_DIRS = {"scripts", "evals"}
# Runs scripts/install.ps1; the overlay's install.md covers Windows instead.
SKIP_FILES = {"skills/auth-setup/references/windows.md"}
MANIFEST_FIELDS = [
    "name", "displayName", "version", "description", "author", "repository",
    "homepage", "icon", "documentationUrl", "supportUrl", "privacyPolicyUrl",
    "termsOfServiceUrl", "license", "keywords",
]
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".txt"}
IMAGE_SUFFIXES = {".png"}
MAX_TEXT_BYTES = 256 * 1024
MAX_FILES = 512
BANNED = [
    (re.compile(r"\|\s*(?:ba|z)?sh\b"), "pipes into a shell"),
    (re.compile(r"\b(?:curl|wget)\s+-[^|`]*\|\s*\w"), "pipes a download into a program"),
    (re.compile(r"\b(?:npx|bunx|uvx|pipx)\s"), "runs a package launcher"),
    (re.compile(r"\b(?:npm|pnpm|yarn|bun)\s+(?:i|install|add)\b|\bpip3?\s+install\b|\bbrew\s+install\b"),
     "installs a package"),
    (re.compile(r"\bgoldsky\s+(?:turbo|compose)\s+install\b"), "installs a CLI extension"),
    (re.compile(r"\$\{?[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)\b"), "reads a credential from the environment"),
]


def copy_tree(src: Path, rel: Path, stage: Path) -> None:
    if src.is_file():
        if src.name.startswith(".") or rel.as_posix() in SKIP_FILES:
            return
        (stage / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, stage / rel)
        return
    if src.name in SKIP_DIRS:
        return
    for child in sorted(src.iterdir()):
        copy_tree(child, rel / child.name, stage)


def build(stage: Path) -> None:
    for source in SOURCES:
        copy_tree(ROOT / source, Path(source), stage)
    for path in sorted(p for p in OVERLAY.rglob("*") if p.is_file()):
        copy_tree(path, path.relative_to(OVERLAY), stage)

    manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    manifest["icon"] = f"./{ICON}"
    (stage / ".claude-plugin").mkdir()
    shutil.copyfile(ROOT / "assets/logo.png", stage / ICON)
    (stage / ".claude-plugin/plugin.json").write_text(
        json.dumps({k: manifest[k] for k in MANIFEST_FIELDS if k in manifest}, indent=2) + "\n")
    mcp = json.loads((ROOT / "mcp.json").read_text())
    (stage / ".mcp.json").write_text(json.dumps(mcp, indent=2) + "\n")


def problems(stage: Path) -> list[str]:
    found = []
    files = sorted(p for p in stage.rglob("*") if p.is_file())
    if len(files) > MAX_FILES:
        found.append(f"{len(files)} files; the directory reviews plugins with more than {MAX_FILES}")
    for path in files:
        rel = path.relative_to(stage).as_posix()
        data = path.read_bytes()
        if path.suffix in IMAGE_SUFFIXES:
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                found.append(f"{rel}: not a PNG")
            continue
        if path.suffix not in TEXT_SUFFIXES and rel != "LICENSE":
            found.append(f"{rel}: only Markdown, text, JSON, YAML and PNG files are allowed")
            continue
        if len(data) > MAX_TEXT_BYTES:
            found.append(f"{rel}: over {MAX_TEXT_BYTES // 1024} KiB")
        if data.startswith(b"#!") or b"\0" in data:
            found.append(f"{rel}: starts with #! or holds a NUL byte")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            found.append(f"{rel}: not UTF-8")
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for pattern, label in BANNED:
                if pattern.search(line):
                    found.append(f"{rel}:{number}: {label}: {line.strip()}")
    return found


def differences(a: Path, b: Path) -> list[str]:
    if not b.is_dir():
        return [f"{b.relative_to(ROOT)} does not exist"]
    files_a = {p.relative_to(a).as_posix() for p in a.rglob("*") if p.is_file()}
    files_b = {p.relative_to(b).as_posix() for p in b.rglob("*") if p.is_file()}
    out = [f"missing {f}" for f in sorted(files_a - files_b)]
    out += [f"extra {f}" for f in sorted(files_b - files_a)]
    out += [f"stale {f}" for f in sorted(files_a & files_b)
            if not filecmp.cmp(a / f, b / f, shallow=False)]
    return out


def main() -> int:
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        print("Usage: build-claude-plugin.py [--check]", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "goldsky"
        stage.mkdir()
        build(stage)
        found = problems(stage)
        if found:
            print("The Claude directory would refuse plugins/goldsky:", *found, sep="\n  ", file=sys.stderr)
            return 1
        if check:
            stale = differences(stage, OUT)
            if stale:
                print("plugins/goldsky is out of date. Run `npm --prefix tools run build:claude` and commit it:",
                      *stale, sep="\n  ", file=sys.stderr)
                return 1
            print("plugins/goldsky is up to date")
            return 0
        shutil.rmtree(OUT, ignore_errors=True)
        shutil.copytree(stage, OUT)
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
