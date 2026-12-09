#!/usr/bin/env python3
"""Check an RCA report against its evidence register. Standard library only.

    python3 rca_check.py check reports/RCA-2026-001.md --evidence evidence.csv --root .
    python3 rca_check.py register evidence.csv        # the register as a Markdown section

`check` exits 1 when a citation is not in the register, a source does not exist, a quote is not
in the cited file, or a timeline, hypothesis or root-cause row has no evidence.
The register format is described in references/evidence.md.
"""
import argparse
import csv
import gzip
import re
import sys
from pathlib import Path

KINDS = {"record", "document", "data", "absence", "statement"}
COLUMNS = ["id", "kind", "source", "locator", "quote", "script", "shows"]
CITE = re.compile(r"\[(E\d+)\]")
STATUSES = ("verified", "ruled out", "open")
# Sections whose table rows must each carry evidence, by a word in the heading.
EVIDENCE_SECTIONS = ("timeline", "hypothes", "root cause")
NO_EVIDENCE_OK = re.compile(r"missing evidence|unknown|to be (assigned|confirmed)|\bopen\b", re.I)
WEAK = re.compile(r"\b(probably|presumably|most likely|operator error|human error)\b", re.I)


def squash(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def read_text(path):
    """The file's text, or None when it cannot be searched (PDF, images, office files)."""
    try:
        raw = gzip.open(path, "rb").read() if path.suffix == ".gz" else path.read_bytes()
    except OSError:
        return None
    if b"\x00" in raw[:4096] or raw[:5] == b"%PDF-":
        return None
    return raw.decode("utf-8", errors="replace")


def load_register(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"{path}: missing column(s): {', '.join(missing)}")
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in reader]


def check_register(rows, root):
    errors, unverified, seen = [], [], set()
    for n, row in enumerate(rows, start=2):
        eid, kind = row["id"], row["kind"]
        where = f"evidence row {n} ({eid or 'no id'})"
        if not re.fullmatch(r"E\d+", eid):
            errors.append(f"{where}: id must be E and a number")
        if eid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(eid)
        if kind not in KINDS:
            errors.append(f"{where}: kind must be one of {', '.join(sorted(KINDS))}")
            continue
        if not row["shows"]:
            errors.append(f"{where}: 'shows' is empty")
        if not row["source"]:
            errors.append(f"{where}: 'source' is empty")
            continue
        if kind == "statement":
            continue
        names = [s.strip() for s in row["source"].split(";")] if kind == "absence" else [row["source"]]
        paths = [root / name for name in names if name]
        for p in paths:
            if not p.is_file():
                errors.append(f"{where}: source not found: {p.relative_to(root)}")
        if kind in ("data", "absence") and not row["locator"]:
            errors.append(f"{where}: 'locator' is empty (column and time window, or what was searched)")
        if kind == "data":
            if not row["script"]:
                errors.append(f"{where}: 'script' is empty; data evidence needs the script that computed it")
            elif not (root / row["script"]).is_file():
                errors.append(f"{where}: script not found: {row['script']}")
        if row["script"] and kind == "absence" and not (root / row["script"]).is_file():
            errors.append(f"{where}: script not found: {row['script']}")
        if kind in ("record", "document") and paths and paths[0].is_file():
            if not row["quote"]:
                errors.append(f"{where}: 'quote' is empty")
                continue
            text = read_text(paths[0])
            if text is None:
                unverified.append(f"{eid}: {row['source']} cannot be searched; check the quote by hand")
            elif squash(row["quote"]) not in squash(text):
                errors.append(f"{where}: quote not found in {row['source']}: \"{row['quote'][:80]}\"")
    return errors, unverified


def check_report(report, ids):
    errors, warnings, cited = [], [], set()
    section, in_register, header_seen = "", False, False
    for n, line in enumerate(report.read_text(encoding="utf-8").splitlines(), start=1):
        heading = re.match(r"#+\s+(.*)", line)
        if heading:
            section = heading.group(1).lower()
            in_register = "evidence register" in section
            header_seen = False
            continue
        if in_register:
            continue
        found = CITE.findall(line)
        cited.update(found)
        for eid in found:
            if eid not in ids:
                errors.append(f"report line {n}: {eid} is not in the evidence register")
        if WEAK.search(line):
            warnings.append(f"report line {n}: \"{WEAK.search(line).group(1)}\": a claim needs a "
                            f"status and evidence, and a person is not a root cause")
        if not line.lstrip().startswith("|"):
            header_seen = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not header_seen or all(re.fullmatch(r":?-+:?", c) for c in cells):
            header_seen = True
            continue
        if not any(key in section for key in EVIDENCE_SECTIONS) or not any(cells[1:]):
            continue
        text = " ".join(cells)
        if "hypothes" in section and not any(s in text.lower() for s in STATUSES):
            errors.append(f"report line {n}: hypothesis without a status ({', '.join(STATUSES)})")
        if not found and not NO_EVIDENCE_OK.search(text):
            errors.append(f"report line {n}: row in \"{section}\" cites no evidence")
    return errors, warnings, cited


def cmd_check(args):
    root = Path(args.root).resolve()
    rows = load_register(args.evidence)
    errors, unverified = check_register(rows, root)
    ids = {r["id"] for r in rows}
    rep_errors, warnings, cited = check_report(Path(args.report), ids)
    errors += rep_errors
    unused = sorted(ids - cited, key=lambda e: int(e[1:]) if e[1:].isdigit() else 0)
    if unused:
        warnings.append("in the register but never cited: " + ", ".join(unused))
    for title, items in (("ERROR", errors), ("NOT VERIFIED", unverified), ("WARNING", warnings)):
        for item in items:
            print(f"{title}: {item}")
    print(f"{len(rows)} evidence entries, {len(cited)} cited, {len(errors)} errors, "
          f"{len(unverified)} not verified, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


def cmd_register(args):
    def cell(text):
        return text.replace("|", "\\|").replace("\n", " ")
    print("\n## Evidence register\n")
    print("| Id | Kind | Source | Where | Quote | Script | Shows |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for r in load_register(args.evidence):
        print("| " + " | ".join(cell(r[c]) for c in COLUMNS) + " |")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check a report against the evidence register")
    check.add_argument("report")
    check.add_argument("--evidence", default="evidence.csv")
    check.add_argument("--root", default=".", help="the case folder that source paths are relative to")
    check.set_defaults(func=cmd_check)
    register = sub.add_parser("register", help="print the register as a Markdown section")
    register.add_argument("evidence")
    register.set_defaults(func=cmd_register)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
