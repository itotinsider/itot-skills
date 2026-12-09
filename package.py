#!/usr/bin/env python3
"""Package a skill folder as dist/<name>.skill (a zip with the folder at its top level).

    python3 package.py asset-centric-uns            # build dist/asset-centric-uns.skill
    python3 package.py --all                        # build every skill folder in the repo
    python3 package.py --check asset-centric-uns    # fail when dist/ is not what the folder builds

The build is reproducible: the same files always give the same bytes, so an unchanged skill
leaves no diff in Git. Standard library only.
"""
import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {"__pycache__", "evals", ".git"}
SKIP_FILES = {".DS_Store"}


def skill_folders():
    return sorted(p.parent.name for p in ROOT.glob("*/SKILL.md"))


def build(name):
    folder = ROOT / name
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not front:
        sys.exit(f"{name}/SKILL.md: no frontmatter")
    declared = re.search(r"^name:\s*(\S+)\s*$", front.group(1), re.M)
    if not declared or declared.group(1) != name:
        sys.exit(f"{name}/SKILL.md: 'name' must be '{name}', the folder's name")
    if not re.search(r"^description:\s*\S", front.group(1), re.M):
        sys.exit(f"{name}/SKILL.md: 'description' is missing")
    files = sorted(p for p in folder.rglob("*") if p.is_file() and p.name not in SKIP_FILES
                   and not SKIP_DIRS & set(p.relative_to(folder).parts) and p.suffix != ".pyc")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(str(Path(name) / p.relative_to(folder)).replace("\\", "/"), (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if p.suffix in (".py", ".sh") else 0o644) << 16
            z.writestr(info, p.read_bytes())
    return buf.getvalue(), len(files)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skills", nargs="*", help="skill folder names")
    ap.add_argument("--all", action="store_true", help="every folder that holds a SKILL.md")
    ap.add_argument("--check", action="store_true", help="compare with dist/ and change nothing")
    args = ap.parse_args()
    names = skill_folders() if args.all else args.skills
    if not names:
        ap.error("name a skill folder, or use --all")
    stale = 0
    for name in names:
        data, count = build(name)
        target = ROOT / "dist" / f"{name}.skill"
        if args.check:
            ok = target.exists() and target.read_bytes() == data
            print(f"{target.relative_to(ROOT)}: {'up to date' if ok else 'OUT OF DATE, run package.py ' + name}")
            stale += not ok
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
            print(f"{target.relative_to(ROOT)}: {count} files, {len(data)} bytes")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
