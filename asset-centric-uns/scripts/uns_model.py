#!/usr/bin/env python3
"""Check, format and project a uns-model/0.1 file (see references/model-format.md).

    python3 uns_model.py check   uns-model.json [--sources DIR]
    python3 uns_model.py project uns-model.json --out DIR
    python3 uns_model.py fmt     uns-model.json

check    structure, references, naming rules, citations, mapping accounting, coverage.
         With --sources, quotes and signals are looked up in the source files (CSV and text
         directly, PDFs through `pdftotext` when it is installed). Exit code 1 on any failure.
project  writes tree.txt, mqtt-topics.csv, opcua-nodes.csv, graph-nodes.csv, graph-edges.csv,
         mapping.csv and gaps.csv. Generated files: never edit them by hand.
fmt      rewrites the model in a stable order, so a change shows up as a small diff.

Standard library only.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

FORMAT = "uns-model/0.1"
KINDS = ["measurement", "setpoint", "state", "command", "parameter", "calculated", "event"]
NEEDS_UNIT = {"measurement", "setpoint"}
NOT_RETAINED = {"command", "event"}
SOURCE_KINDS = {"signals", "assets", "document", "records"}
CASES = {
    "PascalCase": re.compile(r"^[A-Z][A-Za-z0-9]*$"),
    "snake_case": re.compile(r"^[a-z][a-z0-9_]*$"),
    "free": re.compile(r"^.+$"),
}
SEGMENT = re.compile(r"^[A-Za-z0-9_-]+$")   # safe in MQTT topics, OPC UA browse names and file paths
MAX_QUOTE_WORDS = 25
TOP = ("meta", "sources", "levels", "types", "assets", "mappings")


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class Sources:
    """Reads source files once, for quote and signal lookups."""

    def __init__(self, folder, sources):
        self.folder, self.sources, self.text, self.columns = folder, sources, {}, {}

    def path(self, sid):
        return Path(self.folder) / self.sources[sid]["path"]

    def read(self, sid):
        """Searchable text, False when the file is missing, None when it can't be read here."""
        if sid in self.text:
            return self.text[sid]
        p = self.path(sid)
        if not p.exists():
            out = False
        elif p.suffix.lower() == ".pdf":
            out = None
            if shutil.which("pdftotext"):
                out = squash(subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout)
        else:
            raw = p.read_text(encoding="utf-8", errors="replace")
            if p.suffix.lower() == ".csv":
                with p.open(newline="", encoding="utf-8", errors="replace") as f:
                    raw += "\n" + "\n".join(cell for row in csv.reader(f) for cell in row)
            out = squash(raw)
        self.text[sid] = out
        return out

    def column(self, sid, column):
        """All values of one CSV column, or None when it can't be read."""
        key = (sid, column)
        if key not in self.columns:
            p = self.path(sid)
            self.columns[key] = None
            if p.exists() and p.suffix.lower() == ".csv":
                with p.open(newline="", encoding="utf-8", errors="replace") as f:
                    rows = list(csv.DictReader(f))
                if rows and column in rows[0]:
                    self.columns[key] = [r[column] for r in rows if r[column]]
        return self.columns[key]


def asset_paths(model):
    """{view id: {asset id: [segments]}} for every view. A view starts at its root assets."""
    assets = {a["id"]: a for a in model["assets"]}
    children = {}
    for a in model["assets"]:
        children.setdefault(a.get("parent"), []).append(a["id"])
    version = model["meta"].get("version")
    views = model.get("views") or [{"id": "hierarchy", "title": "Hierarchy", "roots": {"top": True}}]
    out = {}
    for v in views:
        roots, sel = [], v.get("roots", {"top": True})
        for a in model["assets"]:
            if (sel.get("top") and not a.get("parent")) or a.get("type") in sel.get("types", []) \
                    or a.get("level") in sel.get("levels", []) or a["id"] in sel.get("ids", []):
                roots.append(a["id"])
        paths = {}

        def walk(aid, base):
            paths[aid] = base
            for c in sorted(children.get(aid, [])):
                walk(c, base + [assets[c].get("segment", "?")])

        for r in roots:
            template = v.get("root_path", ["{segment}"])
            head = ([version] if version else []) + list(v.get("prefix", []))
            walk(r, head + [resolve(part, assets[r]) for part in template])
        out[v["id"]] = paths
    return out


def resolve(part, asset):
    def get(m):
        value = asset
        for key in m.group(1).split("."):
            value = value.get(key) if isinstance(value, dict) else None
        return "?" if value in (None, "") else str(value)
    return re.sub(r"\{([A-Za-z0-9_.]+)\}", get, part)


# ---------------------------------------------------------------------------------------- check
def check(model, sources_dir):
    errors, notes = [], []
    err = errors.append
    for key in TOP:
        if key not in model:
            err(f"top level: '{key}' is missing")
    if errors:
        return errors, notes
    meta = model["meta"]
    if meta.get("format") != FORMAT:
        err(f"meta.format must be '{FORMAT}'")
    case_name = meta.get("naming", {}).get("case", "PascalCase")
    case = CASES.get(case_name)
    if not case:
        err(f"meta.naming.case must be one of {sorted(CASES)}")
        case = CASES["free"]
    if meta.get("version") and not SEGMENT.match(meta["version"]):
        err("meta.version must be usable as a path segment")

    def name_ok(owner, what, value):
        if not value or not SEGMENT.match(value):
            err(f"{owner}: {what} {value!r} may only hold letters, digits, '_' and '-'")
        elif not case.match(value):
            err(f"{owner}: {what} {value!r} is not {case_name}")

    sources = {}
    for s in model["sources"]:
        sid = s.get("id")
        if not sid or sid in sources:
            err(f"source id missing or duplicate: {sid!r}")
        sources[sid] = s
        if s.get("kind") not in SOURCE_KINDS:
            err(f"source {sid}: kind must be one of {sorted(SOURCE_KINDS)}")
        if not s.get("path"):
            err(f"source {sid}: 'path' is missing")
        if s.get("kind") == "records" and not s.get("joins"):
            err(f"source {sid}: a records source needs 'joins'")
    files = Sources(sources_dir, sources) if sources_dir else None

    def evidence_ok(owner, evidence):
        if not evidence:
            err(f"{owner}: no evidence")
        for e in evidence or []:
            sid, quote = e.get("source"), e.get("quote", "")
            if sid not in sources:
                err(f"{owner}: evidence cites unknown source {sid!r}")
                continue
            if not e.get("where"):
                err(f"{owner}: evidence from {sid} has no 'where'")
            if not quote:
                err(f"{owner}: evidence from {sid} has no 'quote'")
            elif len(quote.split()) > MAX_QUOTE_WORDS:
                err(f"{owner}: quote from {sid} is longer than {MAX_QUOTE_WORDS} words")
            elif files:
                text = files.read(sid)
                if text is False:
                    err(f"source {sid}: file not found: {files.path(sid)}")
                elif text is None:
                    notes.append(f"source {sid}: quotes not checked (PDF, and pdftotext is not installed)")
                elif squash(quote) not in text:
                    err(f"{owner}: quote not found in {sid}: {quote!r}")

    def basis_ok(owner, item):
        if item.get("basis") not in ("stated", "derived"):
            err(f"{owner}: basis must be 'stated' or 'derived'")
        if item.get("basis") == "derived" and not item.get("reasoning"):
            err(f"{owner}: a derived entry needs 'reasoning'")

    levels = [lv.get("id") for lv in model["levels"]]
    if len(set(levels)) != len(levels) or not all(levels):
        err("levels: ids are missing or duplicate")

    types = {}
    for t in model["types"]:
        tid = t.get("id")
        if not tid or tid in types:
            err(f"type id missing or duplicate: {tid!r}")
        types[tid] = t
        seen = set()
        for a in t.get("attributes", []):
            aid = a.get("id")
            owner = f"type {tid}, attribute {aid}"
            if aid in seen:
                err(f"{owner}: duplicate")
            seen.add(aid)
            name_ok(owner, "id", aid)
            if a.get("kind") not in KINDS:
                err(f"{owner}: kind must be one of {KINDS}")
            if a.get("kind") in NEEDS_UNIT and a.get("unit") in (None, ""):
                err(f"{owner}: a {a.get('kind')} needs a unit (use \"1\" for a dimensionless ratio)")
            if a.get("kind") == "state" and a.get("datatype") == "enum" and not a.get("values"):
                err(f"{owner}: an enum state lists its 'values'")
        if not t.get("attributes"):
            err(f"type {tid}: no attributes")
        if not t.get("reasoning"):
            err(f"type {tid}: say in 'reasoning' why these assets are one type")
        evidence_ok(f"type {tid}", t.get("evidence"))

    assets = {}
    for a in model["assets"]:
        aid = a.get("id")
        if not aid or aid in assets:
            err(f"asset id missing or duplicate: {aid!r}")
        assets[aid] = a
    siblings = {}
    for aid, a in assets.items():
        owner = f"asset {aid}"
        name_ok(owner, "segment", a.get("segment"))
        if a.get("level") not in levels:
            err(f"{owner}: level {a.get('level')!r} is not in 'levels'")
        parent = a.get("parent")
        if parent is not None and parent not in assets:
            err(f"{owner}: parent {parent!r} is not an asset")
        elif parent is not None and a.get("level") in levels and assets[parent].get("level") in levels \
                and levels.index(a["level"]) < levels.index(assets[parent]["level"]):
            err(f"{owner}: level {a['level']} sits above its parent's level {assets[parent]['level']}")
        if a.get("type") is not None and a["type"] not in types:
            err(f"{owner}: type {a['type']!r} is not defined")
        key = (parent, a.get("segment"))
        if key in siblings:
            err(f"{owner}: same segment {a.get('segment')!r} as {siblings[key]} under one parent")
        siblings[key] = aid
        basis_ok(owner, a)
        evidence_ok(owner, a.get("evidence"))
    for aid in assets:                                   # no loops in the hierarchy
        seen, cur = set(), aid
        while cur is not None and cur in assets:
            if cur in seen:
                err(f"asset {aid}: the parent chain loops")
                break
            seen.add(cur)
            cur = assets[cur].get("parent")
    for aid, a in assets.items():                        # a name is never both a value and a parent
        attrs = {x["id"] for x in types.get(a.get("type"), {}).get("attributes", [])} | {"_meta"}
        for (parent, segment), child in siblings.items():
            if parent == aid and segment in attrs:
                err(f"asset {aid}: '{segment}' is both an attribute and the child {child}")

    rel_types = {r.get("id") for r in model.get("relationship_types", [])}
    seen = set()
    for r in model.get("relationships", []):
        key = (r.get("type"), r.get("from"), r.get("to"))
        owner = f"relationship {key[1]} -{key[0]}-> {key[2]}"
        if key in seen:
            err(f"{owner}: duplicate")
        seen.add(key)
        if key[0] not in rel_types:
            err(f"{owner}: type is not declared in 'relationship_types'")
        for end in ("from", "to"):
            if r.get(end) not in assets:
                err(f"{owner}: '{end}' is not an asset")
        basis_ok(owner, r)
        evidence_ok(owner, r.get("evidence"))

    rules = {}
    for r in model.get("mapping_rules", []):
        if not r.get("id") or r["id"] in rules:
            err(f"mapping rule id missing or duplicate: {r.get('id')!r}")
        rules[r["id"]] = r
        if r.get("source") not in sources:
            err(f"mapping rule {r.get('id')}: unknown source {r.get('source')!r}")
        if not r.get("explanation"):
            err(f"mapping rule {r.get('id')}: 'explanation' is missing")
        try:
            r["_rx"] = re.compile(r["pattern"]) if r.get("pattern") else None
        except re.error as e:
            err(f"mapping rule {r.get('id')}: pattern does not compile: {e}")
            r["_rx"] = None

    accounted, fed = {}, set()
    for m in model["mappings"]:
        key = (m.get("source"), m.get("signal"))
        owner = f"mapping {key[0]}:{key[1]}"
        if key in accounted:
            err(f"{owner}: mapped twice")
        accounted[key] = "mapped"
        if key[0] not in sources:
            err(f"{owner}: unknown source")
        asset = assets.get(m.get("asset"))
        if not asset:
            err(f"{owner}: asset {m.get('asset')!r} does not exist")
        else:
            attrs = {x["id"] for x in types.get(asset.get("type"), {}).get("attributes", [])}
            if m.get("attribute") not in attrs:
                err(f"{owner}: {m.get('attribute')!r} is not an attribute of type {asset.get('type')!r}")
            fed.add((m["asset"], m.get("attribute")))
        rule = m.get("rule")
        if rule:
            if rule not in rules:
                err(f"{owner}: rule {rule!r} is not defined")
            elif rules[rule].get("_rx") and not rules[rule]["_rx"].fullmatch(str(key[1])):
                err(f"{owner}: the signal does not match the pattern of rule {rule}")
        elif not m.get("reasoning"):
            err(f"{owner}: needs a 'rule' or its own 'reasoning'")
        t = m.get("transform")
        if t and not (t.get("formula") or t.get("map")):
            err(f"{owner}: a transform needs a 'formula' or a 'map'")
    for u in model.get("unmapped", []):
        key = (u.get("source"), u.get("signal"))
        if key in accounted:
            err(f"unmapped {key[0]}:{key[1]}: listed twice, or also mapped")
        accounted[key] = "unmapped"
        if not u.get("why"):
            err(f"unmapped {key[0]}:{key[1]}: 'why' is missing")

    for sid, s in sources.items():                       # every signal mapped or listed as unmapped
        if s.get("kind") != "signals":
            continue
        mine = {k[1] for k in accounted if k[0] == sid}
        n_mapped = sum(1 for k, v in accounted.items() if k[0] == sid and v == "mapped")
        line = f"source {sid}: {n_mapped} mapped, {len(mine) - n_mapped} unmapped"
        if files:
            text = files.read(sid)
            listed = files.column(sid, s["signal_column"]) if s.get("signal_column") else None
            if text is False:
                err(f"source {sid}: file not found: {files.path(sid)}")
            elif listed is not None:
                for sig in sorted(set(listed) - mine):
                    err(f"source {sid}: signal {sig!r} is neither mapped nor listed as unmapped")
                for sig in sorted(mine - set(listed)):
                    err(f"source {sid}: signal {sig!r} is not in column '{s['signal_column']}'")
                line += f", of {len(set(listed))} in the file"
            elif text:
                for sig in sorted(mine):
                    if squash(str(sig)) not in text:
                        err(f"source {sid}: signal {sig!r} does not occur in the file")
                line += " (give 'signal_column' for a CSV to check that none was left out)"
        notes.append(line)

    qids = set()
    for q in model.get("open_questions", []):
        qid = q.get("id")
        if not qid or qid in qids:
            err(f"open question id missing or duplicate: {qid!r}")
        qids.add(qid)
        for field in ("question", "why"):
            if not q.get(field):
                err(f"open question {qid}: '{field}' is missing")
        for ref in q.get("about", []):
            if ref not in assets and ref not in types:
                err(f"open question {qid}: 'about' names {ref!r}, which is neither an asset nor a type")

    for v in model.get("views", []):
        for aid, path in asset_paths(model).get(v.get("id"), {}).items():
            bad = [p for p in path if not SEGMENT.match(p)]
            if bad:
                err(f"view {v.get('id')}: asset {aid} gets the path segment {bad[0]!r}")

    gaps = find_gaps(model, fed)
    derived = sum(1 for x in list(assets.values()) + model.get("relationships", []) if x.get("basis") == "derived")
    notes.append(f"{len(assets)} assets, {len(types)} types, {len(model.get('relationships', []))} relationships, "
                 f"{derived} derived entries, {len(model.get('mapping_rules', []))} mapping rules, "
                 f"{len(model.get('open_questions', []))} open questions")
    if gaps:
        notes.append(f"{len(gaps)} attributes have no source signal (see gaps.csv after 'project')")
    return errors, notes


def find_gaps(model, fed=None):
    if fed is None:
        fed = {(m.get("asset"), m.get("attribute")) for m in model["mappings"]}
    types = {t["id"]: t for t in model["types"]}
    return [(a["id"], x["id"], x.get("kind")) for a in model["assets"]
            for x in types.get(a.get("type"), {}).get("attributes", [])
            if x.get("kind") in ("measurement", "setpoint", "state") and (a["id"], x["id"]) not in fed]


# -------------------------------------------------------------------------------------- project
def project(model, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    types = {t["id"]: t for t in model["types"]}
    assets = {a["id"]: a for a in model["assets"]}
    paths = asset_paths(model)
    primary = next(iter(paths))
    feeds = {}
    for m in model["mappings"]:
        feeds.setdefault((m["asset"], m["attribute"]), []).append(f"{m['source']}:{m['signal']}")

    def write(name, header, rows):
        with (out / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        print(f"{name}: {len(rows)} rows")

    lines, topics, nodes = [], [], []
    for view, vpaths in paths.items():
        lines.append(f"# view: {view}")
        for aid, path in sorted(vpaths.items(), key=lambda kv: kv[1]):
            a = assets[aid]
            t = types.get(a.get("type"))
            lines.append(f"{'  ' * (len(path) - 1)}{path[-1]}   [{a.get('level')}"
                         + (f", {a['type']}" if t else "") + f"]  {a.get('name', '')}")
            nodes.append([view, "/".join(path), "Object", a.get("type") or "FolderType", "", "", aid, ""])
            if not t:
                continue
            topics.append([view, "/".join(path + ["_meta"]), aid, "_meta", "parameter", "json", "", "yes", ""])
            for x in t["attributes"]:
                src = "; ".join(feeds.get((aid, x["id"]), []))
                if x["kind"] == "parameter":
                    nodes.append([view, "/".join(path + [x["id"]]), "Property", "", x.get("datatype", ""),
                                  x.get("unit", ""), aid, x["id"]])
                    continue
                lines.append(f"{'  ' * len(path)}· {x['id']}  ({x['kind']}"
                             + (f", {x['unit']}" if x.get("unit") else "") + ")")
                topics.append([view, "/".join(path + [x["id"]]), aid, x["id"], x["kind"], x.get("datatype", ""),
                               x.get("unit", ""), "no" if x["kind"] in NOT_RETAINED else "yes", src])
                nodes.append([view, "/".join(path + [x["id"]]), "Method" if x["kind"] == "command" else "Variable",
                              "", x.get("datatype", ""), x.get("unit", ""), aid, x["id"]])
        lines.append("")
    (out / "tree.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"tree.txt: {len(lines)} lines")
    write("mqtt-topics.csv", ["view", "topic", "asset", "attribute", "kind", "datatype", "unit", "retain", "fed_by"], topics)
    write("opcua-nodes.csv", ["view", "browse_path", "node_class", "type_definition", "datatype", "unit", "asset", "attribute"], nodes)

    gnodes = [[a["id"], "Asset", a.get("name", ""), a.get("level", ""), a.get("type") or "",
               json.dumps(a.get("identifiers", {}), ensure_ascii=False)] for a in model["assets"]]
    gnodes += [[f"type:{t['id']}", "Type", t.get("name", t["id"]), "", "", ""] for t in model["types"]]
    edges = [[a["id"], "part_of", a["parent"], "", ""] for a in model["assets"] if a.get("parent")]
    edges += [[a["id"], "instance_of", f"type:{a['type']}", "", ""] for a in model["assets"] if a.get("type")]
    edges += [[r["from"], r["type"], r["to"], r.get("basis", ""), json.dumps(r.get("properties", {}), ensure_ascii=False)]
              for r in model.get("relationships", [])]
    write("graph-nodes.csv", ["id", "label", "name", "level", "type", "identifiers"], gnodes)
    write("graph-edges.csv", ["from", "type", "to", "basis", "properties"], edges)

    rows = []
    for m in model["mappings"]:
        t = m.get("transform") or {}
        path = paths[primary].get(m["asset"], ["?"])
        rows.append([m["source"], m["signal"], m["asset"], m["attribute"], "/".join(path + [m["attribute"]]),
                     t.get("from_unit", ""), t.get("to_unit", ""),
                     t.get("formula") or json.dumps(t.get("map", ""), ensure_ascii=False).strip('"'),
                     m.get("rule", "")])
    write("mapping.csv", ["source", "signal", "asset", "attribute", "path", "from_unit", "to_unit", "transform", "rule"], rows)
    write("gaps.csv", ["asset", "attribute", "kind"], find_gaps(model))


# ------------------------------------------------------------------------------------------ fmt
def fmt(model, path):
    by_id = lambda x: str(x.get("id"))
    for key in ("sources", "types", "assets", "open_questions", "mapping_rules", "relationship_types"):
        if key in model:
            model[key] = sorted(model[key], key=by_id)
    model["mappings"] = sorted(model["mappings"], key=lambda m: (str(m.get("source")), str(m.get("signal"))))
    if "unmapped" in model:
        model["unmapped"] = sorted(model["unmapped"], key=lambda m: (str(m.get("source")), str(m.get("signal"))))
    if "relationships" in model:
        model["relationships"] = sorted(model["relationships"], key=lambda r: (str(r.get("type")), str(r.get("from")), str(r.get("to"))))
    Path(path).write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"formatted {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("model")
    c.add_argument("--sources", help="folder the source paths are relative to; switches on the lookups")
    p = sub.add_parser("project")
    p.add_argument("model")
    p.add_argument("--out", required=True)
    f = sub.add_parser("fmt")
    f.add_argument("model")
    args = ap.parse_args()
    model = load(args.model)
    if args.cmd == "fmt":
        return fmt(model, args.model) or 0
    errors, notes = check(model, getattr(args, "sources", None))
    if args.cmd == "project":
        if errors:
            print(f"the model has {len(errors)} problem(s): run 'check' and fix them first")
            return 1
        return project(model, args.out) or 0
    for n in dict.fromkeys(notes):
        print(n)
    for e in errors:
        print("FAIL", e)
    print("OK" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
