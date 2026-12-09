# The model file (`uns-model/0.1`)

One JSON file holds the canonical model. Everything else (topic lists, address spaces, tables) is
generated from it by `scripts/uns_model.py project`. It is a working format for proposing and
reviewing a namespace, kept deliberately small. It is not a standard.

## Contents

1. Top level
2. Sources
3. Evidence, stated and derived
4. Levels
5. Types and attributes
6. Assets
7. Relationships
8. Mappings and mapping rules
9. Views
10. Open questions
11. A minimal example

## 1. Top level

```json
{
  "meta": { "format": "uns-model/0.1", "title": "…", "scope": "…", "status": "draft",
            "version": "v1", "naming": { "case": "PascalCase" } },
  "sources": [], "levels": [], "types": [], "assets": [],
  "relationship_types": [], "relationships": [],
  "mapping_rules": [], "mappings": [], "unmapped": [],
  "views": [], "open_questions": []
}
```

- `meta.version` becomes the first segment of every projected path (`v1/…`). Raise it when a
  name is removed or renamed, not when something is added.
- `meta.naming.case` is `PascalCase`, `snake_case` or `free`. It applies to asset segments and
  attribute ids. Segments may only hold letters, digits, `_` and `-` in every case.
- `relationship_types`, `relationships`, `mapping_rules`, `unmapped`, `views` and
  `open_questions` may be left out when empty.

## 2. Sources

Every file the model was read from or points to.

| Field | Meaning |
| --- | --- |
| `id` | Short name used in evidence and mappings |
| `path` | Path relative to the folder given to `check --sources` |
| `title` | What the file is, with system and date if known |
| `kind` | `signals` (tags, nodes, topics: things to map), `assets` (registers, equipment lists), `document` (manuals, drawings, descriptions), `records` (transactions the namespace points to) |
| `signal_column` | For a CSV of kind `signals`: the column that holds the signal name. With it, the checker verifies that **every** signal in the file is either mapped or listed in `unmapped` |
| `joins` | For `records`: which column matches which asset property, e.g. `{"column": "functional_location", "matches": "identifiers.cmms"}` |

## 3. Evidence, stated and derived

Assets, types and relationships each carry at least one piece of evidence:

```json
{ "source": "asset-register", "where": "functional_location=WL01-OVN-AIR", "quote": "Oven air circulation" }
```

- `where`: for a table the row's key, for a document the section, for a drawing the sheet.
- `quote`: at most 25 words, copied exactly. The checker looks for it in the source file.

Assets and relationships also say how they were found:

- `"basis": "stated"`: the source says it.
- `"basis": "derived"`, with `"reasoning"`: one sentence on what was matched or read from a name.

## 4. Levels

The hierarchy levels this model uses, top first. Only levels that are actually used.

```json
{ "id": "ProductionLine", "meaning": "ISA-95 work center for discrete production: one line" }
```

A child's level may not sit above its parent's.

## 5. Types and attributes

```json
{
  "id": "HeatingZone",
  "name": "Oven heating zone",
  "based_on": "own",
  "reasoning": "Both zones carry the same seven signals.",
  "attributes": [
    { "id": "TemperatureTop", "kind": "measurement", "datatype": "float", "unit": "°C",
      "description": "Air temperature above the belt" },
    { "id": "BurnerState", "kind": "state", "datatype": "enum", "values": ["Off", "Ignition", "On", "Fault"] }
  ],
  "evidence": []
}
```

- `kind`: `measurement`, `setpoint`, `state`, `command`, `parameter`, `calculated`, `event`
  (see `standards.md`, section 4).
- `unit` is required for a `measurement` and a `setpoint`. Use the unit the namespace will
  publish, not necessarily the source's; conversions go in the mapping. Use `"1"` for a ratio.
- Optional per attribute: `range` (`[low, high]`), `description`, `semantic_id` (a reference to a
  shared definition such as an ECLASS or IEC CDD property, when the user has one).
- `based_on`: `own`, or the published type it follows (an OPC UA companion specification, an
  industry class).

## 6. Assets

```json
{
  "id": "WL01-OVN-HZ1",
  "name": "Oven heating zone 1",
  "segment": "HeatingZone01",
  "level": "EquipmentModule",
  "parent": "WL01-OVN",
  "type": "HeatingZone",
  "identifiers": { "cmms": "WL01-OVN-HZ1", "historian_prefix": "Oven_HeatingZone01" },
  "physical_asset": { "manufacturer": "…", "model": "…", "serial": "…" },
  "minted_id": false,
  "basis": "derived",
  "reasoning": "Read from the second position of the historian tag names.",
  "evidence": []
}
```

- `id` is the asset's stable identity: the site's own identifier when there is one. It does not
  change when the asset moves in the hierarchy. Set `"minted_id": true` when you had to build it.
- `segment` is its name in the path, under its parent. This is where the naming rules apply.
- `type` is `null` for purely structural assets (an enterprise, a site, an area).
- `identifiers`: the asset's id in each system that knows it. This is what lets systems be joined.
- `physical_asset`: only when a source gives it. The asset is the role; this is the thing
  currently filling it.

## 7. Relationships

Declare each type once, then use it.

```json
"relationship_types": [
  { "id": "feeds", "meaning": "Material flows from the first asset to the second" },
  { "id": "depends_on", "meaning": "The first asset needs the second to work; 'kind' says for what" }
],
"relationships": [
  { "type": "depends_on", "from": "WL01-OVN", "to": "UTL-GAS", "properties": { "kind": "fuel" },
    "basis": "stated", "evidence": [] }
]
```

A short, common vocabulary: `feeds`, `depends_on`, `measures`, `controls`, `located_in`,
`same_as` (the same thing under two ids). The parent link and the type link are already in the
asset; don't repeat them here.

## 8. Mappings and mapping rules

A mapping connects one source signal to one attribute of one asset. With thousands of signals,
nobody reviews mappings one by one, so mappings point to the **rule** that produced them and
reviewers read the rules.

```json
"mapping_rules": [
  { "id": "R1", "source": "historian-tags",
    "pattern": "(?P<area>[A-Za-z]+)_(?P<module>[A-Za-z]+\\d*)_(?P<attribute>[A-Za-z0-9]+)",
    "explanation": "Tag names are Area_Module_Metric: the area and module name the asset, the metric the attribute." }
],
"mappings": [
  { "source": "historian-tags", "signal": "Oven_HeatingZone01_TemperatureTop",
    "asset": "WL01-OVN-HZ1", "attribute": "TemperatureTop", "rule": "R1" },
  { "source": "historian-tags", "signal": "OVN_TT_17", "asset": "WL01-OVN-HZ1", "attribute": "TemperatureBottom",
    "reasoning": "Loop sheet 4 lists TT-17 as the bottom element of zone 1.",
    "transform": { "from_unit": "°F", "to_unit": "°C", "formula": "(x - 32) / 1.8" } }
],
"unmapped": [
  { "source": "historian-tags", "signal": "TEST_123", "why": "No asset or description; looks like a commissioning leftover." }
]
```

- A mapping has a `rule`, or its own `reasoning`. If the rule has a `pattern`, the signal must
  match it.
- `transform`: a `formula` in `x`, or a `map` for enumerations (`{"0": "Off", "1": "On"}`), plus
  `from_unit` and `to_unit` when units change. Time zone corrections go here too.
- A signal is mapped once. If two signals feed the same attribute (a redundant sensor, the same
  value in two systems), that is a finding: model the second sensor, or record `same_as`.
- Every signal of a `signals` source ends up in `mappings` or `unmapped`.

## 9. Views

Without `views`, there is one: the hierarchy, from the top assets down. Add a view when the same
assets need a second structure.

```json
"views": [
  { "id": "plant", "title": "Owner's plant structure", "roots": { "top": true } },
  { "id": "fleet", "title": "Machine builder's fleet, by serial",
    "prefix": ["Fleet"], "roots": { "types": ["Turbine"] },
    "root_path": ["{identifiers.customer}", "{identifiers.site}", "{physical_asset.serial}"] }
]
```

- `roots`: where the view starts: `{"top": true}`, or assets selected by `types`, `levels` or `ids`.
- `root_path`: the path segments of each root, as templates over the asset's fields. Below a
  root, the view follows the hierarchy.
- `prefix`: fixed segments after the version.

## 10. Open questions

```json
{ "id": "Q-001", "about": ["WL01-OVN"], "question": "…", "why": "…",
  "ask": "A role, not a name", "evidence": [] }
```

`about` names assets or types.

## 11. A minimal example

A complete, valid model with one line, one oven and two signals is in
`assets/minimal-model.json`, next to its two source files. Run the checker on it to see the output:

```bash
python3 scripts/uns_model.py check assets/minimal-model.json --sources assets/
```
