# From the model to an environment

The model is the design. A projection is how it lands in one technology. `scripts/uns_model.py
project` writes the mechanical part; this file covers the decisions each environment adds and the
constraints it brings. In the proposal's Implementation section, cover only the environments the
user named, and show a short excerpt of the generated file for each.

## Contents

1. What every projection shares
2. MQTT broker
3. Sparkplug B
4. OPC UA
5. Historian or SQL store
6. Graph
7. Platforms with their own model (i3X-capable, AAS, B2MML)

## 1. What every projection shares

**Path.** `<version>/<view prefix>/<asset segments…>/<attribute>`. The version comes first, so a
breaking change can run next to the old structure while readers move over.

**Naming rules.** Segments hold letters, digits, `_` and `-` only: no spaces, no `/ + # $ .`,
which are separators or wildcards somewhere. One case style. Singular names. Counters with a fixed
width (`Pump01`, not `Pump1`), so lists sort. No unit and no data type in a name (`Temperature`,
not `Temp_degC` or `fTemp`): they are properties of the attribute, and they change. A name is
never both a value and a parent, because some brokers and most address spaces cannot hold a value
on a branch.

**What a value carries.**

| Field | Why |
| --- | --- |
| `value` | In the attribute's declared data type and unit |
| `timestamp` | The **source's** time, UTC, ISO 8601. A collector's receive time hides delays and buffering |
| `quality` | At least good, uncertain, bad. A reader must be able to tell a stale or substituted value from a measured one. A quality flag reflects the signal path; it does not detect a sensor that reads wrong but plausible values |
| `unit` | Optional in each message when it is fixed in the model; include it when readers have no access to the model |

**Descriptive data stays out of the stream.** Range, description, type, identifiers and nameplate
data change rarely. Publish them once per asset (the generated `_meta` entry), not with every value.

**History is part of the namespace.** A broker holds the current value. Most uses need the past.
Say in the proposal where history lives and that it uses the same paths.

## 2. MQTT broker

Generated: `mqtt-topics.csv` (one row per topic: asset, attribute, kind, data type, unit, retain,
and which source signals feed it).

- One topic per attribute, plus one retained `_meta` topic per asset with its type, identifiers
  and parameters.
- **Retain** current values, so a new subscriber sees the state at once. **Never retain commands
  or events**: a retained start command replays on every reconnect.
- A retained value can be very old. That is why the timestamp and quality are in the payload.
- Use a last-will message per publisher to mark its assets offline.
- Topics are case-sensitive, a leading `/` creates an empty first level, and `$` at the start is
  reserved for the broker.
- Wildcard subscriptions follow the path, so the order of the levels decides which questions are
  cheap. `v1/+/+/+/+/Oven/#` is easy; "all temperatures" is not. Don't rearrange the hierarchy to
  serve one query: that is what the model and the graph are for.
- Decide who may publish where (one writer per topic) and put it in the Governance section.

## 3. Sparkplug B

If the environment uses Sparkplug B, the topic is not free: it is
`spBv1.0/<group>/<message type>/<edge node>/<device>`, and the structure lives in the metric
names inside the payload. Then:

- Map the upper hierarchy levels onto group, edge node and device, and say which level went where.
- Use the remaining path (`Oven/HeatingZone01/TemperatureTop`) as the metric name.
- Types can become Sparkplug templates.
- State plainly in the proposal that subscribers cannot filter by asset path with topic wildcards
  alone, and whether a second, plain-topic projection is planned next to it.

## 4. OPC UA

Generated: `opcua-nodes.csv` (browse path, node class, type definition, data type, unit).

- Assets become Objects, each type an ObjectType, measurements and states Variables, parameters
  Properties, commands Methods.
- The hierarchy uses hierarchical references; the model's other relationships become
  non-hierarchical references. This is the one common environment that can carry both natively.
- Analog values carry their engineering unit and range as properties; every value already
  travels with a status code and a source timestamp.
- NodeIds are for machines and should be stable; browse names are for people. Don't encode the
  path in a string NodeId unless the organisation already does.
- Where a companion specification covers the equipment, a type's `based_on` names it, and the
  proposal says what would have to change to conform. Don't claim conformance.

## 5. Historian or SQL store

Generated: `mapping.csv` (source signal, target asset and attribute, path, conversion).

- Most historians keep their own tag names. The practical route is to **keep the source tags and
  attach the model**: an asset framework or a mapping table from `mapping.csv`. Renaming thousands
  of historian tags is rarely worth it.
- In a relational or time-series store: one table of assets (id, type, parent, identifiers), one
  of attribute definitions, one narrow table of values keyed by asset and attribute. The asset's
  stable `id` is the key, never the path, because paths change with the hierarchy.
- Apply unit conversions once, where data enters, and store the unit with the definition.

## 6. Graph

Generated: `graph-nodes.csv` and `graph-edges.csv` (assets and types as nodes; `part_of`,
`instance_of` and the model's relationships as edges). They load into any property-graph store
or library.

- The graph answers what a tree cannot: what else does this cooling circuit serve, which sensors
  sit on equipment of this type, what is upstream of this unit.
- Values don't belong in the graph. Keep the path or the asset id on the node and fetch values
  from the broker or the historian.

## 7. Platforms with their own model

Many targets already have a model of types, instances and relationships. The canonical model maps
onto them; say how in one table in the proposal.

| Target | Types | Assets | Attributes | Relationships |
| --- | --- | --- | --- | --- |
| An i3X-capable platform | Object types | Object instances, with parent | Attributes of the type, with current and historical values | Hierarchical and non-hierarchical relationships |
| Asset Administration Shell | A type shell | An instance shell per asset | Submodel elements, grouped into submodels (nameplate from `parameter`, operational data from the rest) | Relationship elements; hierarchy through a bill-of-material style submodel |
| B2MML (ISA-95) | Equipment class | Equipment, with its hierarchy level; physical asset separately | Equipment and class properties | Limited: mainly the hierarchy |
| DTDL | Interface | Twin | Property, Telemetry, Command by attribute kind | Relationship |

These are mappings of ideas, to plan an export. Check the target's current specification before
promising a field-by-field fit.
