#!/usr/bin/env python3
"""Install the DSH-adapted mobile-design skill into DeepSeek Harness.

Default destination:
    $DSH_SKILLS_DIR, or <DSH_HOME>/skills, or ~/.dsh/skills

Usage:
    python dsh/install.py
    python dsh/install.py --project
    python dsh/install.py --dest "C:/path/to/skills"
    python dsh/install.py --dry-run
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "skills" / "mobile-design"
SKILL_NAME = "mobile-design"
REQUIRED_FILES = ("SKILL.md", "LICENSE.txt", "scripts/mobile_audit.py")
TEXT_SUFFIXES = {".md", ".py", ".txt"}


def default_destination() -> Path:
    if os.environ.get("DSH_SKILLS_DIR"):
        return Path(os.environ["DSH_SKILLS_DIR"]).expanduser()
    dsh_home = os.environ.get("DSH_HOME")
    base = Path(dsh_home).expanduser() if dsh_home else Path.home() / ".dsh"
    return base / "skills"


def normalize_newlines(path: Path) -> None:
    data = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    path.write_bytes(data)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install the mobile-design skill into DeepSeek Harness (DSH).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Default destination: $DSH_SKILLS_DIR, else <DSH_HOME>/skills, else ~/.dsh/skills.\n"
            "An existing <destination>/mobile-design is replaced; unrelated skills are untouched."
        ),
    )
    parser.add_argument("--dest", help="explicit destination skills directory")
    parser.add_argument(
        "--project",
        action="store_true",
        help="install into <current-directory>/.dsh/skills for project scope",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show the plan without writing files",
    )
    args = parser.parse_args()

    if args.dest and args.project:
        parser.error("use either --dest or --project, not both")

    if args.dest:
        dest = Path(args.dest).expanduser().resolve()
    elif args.project:
        dest = (Path.cwd() / ".dsh" / "skills").resolve()
    else:
        dest = default_destination().resolve()

    missing = [name for name in REQUIRED_FILES if not (SOURCE / name).is_file()]
    if missing:
        print(
            "error: DSH skill payload is missing or incomplete: "
            + ", ".join(missing)
            + f"\nLooked in: {SOURCE}",
            file=sys.stderr,
        )
        return 2

    target = dest / SKILL_NAME
    print(f"Repository : {HERE.parent}")
    print(f"Destination: {dest}")
    print(f"Skill      : {SKILL_NAME} -> {target / 'SKILL.md'}")

    if args.dry_run:
        print("Dry run only - no files were written.")
        return 0

    try:
        dest.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.is_file():
            target.unlink()
        elif target.is_dir():
            shutil.rmtree(target)
        shutil.copytree(SOURCE, target)
        for path in target.rglob("*"):
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                normalize_newlines(path)
    except Exception as exc:
        print(f"error: installation failed: {exc}", file=sys.stderr)
        return 1

    print()
    print(f"Installed {SKILL_NAME} into {dest}")
    print("DSH watches the skill roots and refreshes its catalog without a restart.")
    print("Try /mobile-design or ask for help building, reviewing, or auditing a mobile app.")
    print()
    print("Optional heuristic audit for React Native projects (Python 3.10+):")
    print(f'  python "{target / "scripts" / "mobile_audit.py"}" "<project-path>"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
