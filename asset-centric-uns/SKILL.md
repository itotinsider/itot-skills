---
name: asset-centric-uns
description: Design an asset-centric Unified Namespace (UNS) for any set of industrial data. Reads whatever exists (tag lists, historian exports, OPC UA browse dumps, MQTT topic lists, asset registers, P&IDs, manuals, ERP, MES or CMMS extracts) and proposes one model of assets, types, attributes and relationships, a mapping from every source signal, and ready-made projections for an MQTT broker, OPC UA, a historian or SQL store and a graph. Use this skill whenever the user wants to design, propose, structure, review or clean up a UNS, a namespace, a topic tree or topic structure, an asset model or asset hierarchy, an equipment model, an ISA-95 structure or a tag naming convention, or wants tags, nodes or topics contextualised or mapped onto a common model, even when they never say "UNS".
---

# Asset-centric Unified Namespace

Turn a pile of industrial data into a proposal for one namespace that a team can review, argue
about and implement: in an MQTT broker, an OPC UA server, a historian, a graph or a platform's
own model.

## What "asset-centric" means here

A UNS is a design pattern, not a broker and not a protocol. The broker is one place to implement
it. So this skill never starts from a topic tree. It builds **one canonical model** first and
derives every environment-specific structure from it:

- Every data point is an **attribute of an asset**. Nothing floats free as a tag.
- Every asset is an **instance of a type**. Ten pumps share one definition of what a pump tells you.
- Assets sit in **one hierarchy**, and have **relationships across it** (feeds, depends on,
  measured by). The hierarchy is just one relationship among several.
- An asset keeps **its identity in every system** that knows it (ERP number, functional location,
  tag prefix, serial number), so the systems can be joined.
- Topic trees, address spaces and tables are **projections** of that model. Change the model,
  regenerate them.

The principles come from standards that each solved a part of this (ISA-95, ISO 14224, OPC UA,
the Asset Administration Shell, DTDL, i3X, property graphs). Read `references/standards.md` before
you design: it says which idea to take from which standard, and what to leave alone.

## Ground rules

These exist because a namespace that looks complete and is wrong does more damage than an honest
draft with holes: people build on it.

1. **You propose, people decide.** The output is a draft for review. Say so in it.
2. **Only what the data shows.** Don't add assets, signals or relationships because plants of this
   kind usually have them. General knowledge may shape the design (which level names fit, what a
   sensible type is). It may not invent content.
3. **Every asset, type, mapping and relationship cites its evidence:** the source, where in it,
   and a short exact quote. The checker looks the quotes up, so a made-up citation fails.
4. **Stated or derived.** *Stated*: the source says it. *Derived*: you matched things the sources
   don't equate, or read structure out of a name. Derived entries carry one sentence of reasoning.
   Reviewers read those first.
5. **Flag, don't guess.** A doubt becomes an open question (what, why it matters, who could
   answer), not an entry. Unmapped signals are listed, never dropped.
6. **Keep the site's identifiers.** A functional location, a tag, a serial number stays what it
   is, as an identifier on the asset. New names are for the namespace path only.
7. **Record what the source says, also when it looks wrong,** and raise a question. Never repair
   data silently.
8. **Mind the documents.** P&IDs, HAZOP studies and control narratives are sensitive. If the user
   has not said the tool they are using may read them, ask before you do.

## Workflow

Work through the steps in order. Use code to read and profile data files (counts, patterns,
distinct values); don't page large files through the conversation or estimate from a sample.

### 1. Scope

Find out, from the request or by asking:

- **Which use case comes first.** A namespace designed for nobody in particular is how these
  projects stall. Two or three concrete questions people want answered decide the depth.
- **Which environments it must work in** (MQTT broker, OPC UA, historian, a specific platform).
  This decides which projections matter and which constraints apply.
- **What already exists** and may not change: naming conventions, a corporate hierarchy, a
  standard the company follows.

If nobody is there to ask, choose the most reasonable reading, write the assumptions at the top of
the proposal, and carry on.

### 2. Take stock of the inputs

List every source: what it is, which system it comes from, how many signals or rows, which
identifiers it uses. Then profile each one:

- **Name patterns.** Split names on their separators and count what varies at each position. A
  position with few distinct values is a level or a type; a position with a counter is an
  instance. Recognise conventions that are already there (ISA-5.1 tag letters such as `FIC-101`,
  KKS, IEC 81346 designations, a site's own scheme) and say which one you found.
- **Units, data types, ranges.** Note mixed units for the same quantity across sources.
- **Time.** Time zone, resolution, whether the timestamp is the source's or the collector's.
- **What each source is the authority for.** The asset register for what exists, the control
  system for what is measured, the manual for how the machine is built.

Write down what is missing for the use case. That list goes in the proposal.

### 3. Find the assets and the hierarchy

- Collect asset candidates from every source: register rows, name prefixes, folders in an address
  space, topic segments, equipment named in documents.
- **Separate the role from the physical thing** where the data lets you: the position in the plant
  ("feed pump of line 2") is stable; the pump with a serial number in it gets replaced. The role
  goes in the hierarchy, the physical asset is recorded on it.
- Choose the hierarchy levels. Start from the ISA-95 equipment levels and name them for this
  kind of production (`references/standards.md` has the table). Use only the levels the data
  supports: a level with one member everywhere is noise, unless the company's standard requires it.
- **Start where the data starts.** If no source names the site or the enterprise, don't invent
  them. Begin at the highest level the data shows and ask what sits above it: the answer decides
  the first path segments, and guessing them means renaming everything later.
- An asset that the names imply but no source lists (six functional locations under an oven that
  has none itself) is still an asset. Add it as derived, with a minted id, and raise the gap.
- One hierarchy is canonical. If the data shows a second valid way to organise the same assets
  (a machine builder's fleet by serial number next to the owner's plant structure, a maintenance
  structure next to a production structure), keep it as a **view**, not as a copy.

### 4. Find the types

- Group assets that carry the same set of signals. Each group is a type.
- Every asset with signals needs a type, also when it is the only one of its kind: an attribute
  has to be defined somewhere. Say so in the type's reasoning ("single instance"), so reviewers
  know which types a second instance has confirmed and which are just a first description.
- Before you settle for many single-instance types, look one level down for what repeats: motors,
  fans, valves, drives. If the signals support it (several per component), model those as typed
  child assets. If each component has one signal, leave it as an attribute and mention the choice.
- Define each type's attributes once: name, kind (`measurement`, `setpoint`, `state`, `command`,
  `parameter`, `calculated`, `event`), data type, unit, range if the source gives one.
- An instance that lacks an attribute its type has is a finding (a missing sensor, or a wrong
  grouping). Report it; don't paper over it by splitting types until everything fits.
- Where a published type fits (an OPC UA companion specification, an industry class list), say
  so in the type's `based_on`. Don't force a fit.

### 5. Map every source signal

Each source signal maps to one attribute of one asset, with the conversion it needs (unit,
scaling, enumeration, time zone) and its evidence. Signals you cannot place go to `unmapped` with
the reason. Report coverage per source: mapped, unmapped, and attributes no signal feeds.

### 6. Add what a tree cannot say

- **Relationships across the hierarchy:** what feeds what, what depends on which utility, which
  sensor measures which equipment, which controller reads it. Declare each relationship type the
  model uses; keep the list short.
- **Identity across systems:** the same asset's id in each source, under `identifiers`.
- **Pointers to records:** work orders, lab samples, batch records are not part of the namespace.
  Record where they live and which column joins them to an asset.

### 7. Set the naming and value rules

Decide once and write down, with the reason:

- Path segments: allowed characters, one case style, singular names, no units and no data types in
  names, counters with a fixed width (`Pump01`). Never a name that is both a value and a parent.
  A child doesn't repeat its parent's name (`Oven/UtilityMetering`, not `Oven/OvenUtilityMetering`).
- When a source name breaks a rule, rename it in the namespace, keep the source name in the
  attribute's description and in the mapping, and list every rename in the proposal. When a name
  and its unit disagree (a "mass flow" in Nm³/h, a "total" in kW), keep what the source says and
  raise a question: renaming it would be deciding which half is wrong.
- A version at the root of every projected path, so the structure can change without breaking
  readers.
- What a value carries everywhere: value, unit, source timestamp in UTC, quality. Descriptive data
  (range, description, type) lives in the model, not in every message.

`references/projections.md` has the details per environment.

### 8. Write the model, check it, project it

Write the model as `uns-model.json` (format in `references/model-format.md`), then:

```bash
python3 scripts/uns_model.py check uns-model.json --sources <folder with the source files>
python3 scripts/uns_model.py project uns-model.json --out projections/
```

`check` fails on broken references, naming-rule violations, missing or invented citations and
duplicate mappings, and reports coverage. Fix the model until it passes; never edit the script to
make it pass. `project` writes the tree, the MQTT topic list, the OPC UA browse paths, the graph
tables and the mapping table. Projections are generated, never edited by hand.

### 9. Write the proposal

Write `uns-proposal.md` (or the document type the user asked for) with this structure. Lead with
decisions; put long tables in the generated files and show excerpts.

```markdown
# Unified Namespace proposal: <scope>
Status: draft for review. Based on <n> sources, listed below.

## Summary                 one paragraph, then: assets, types, signals mapped / unmapped, open questions
## Scope and inputs        use cases served; sources (what, from where, size); what was not available
## Design decisions        table: decision | choice | why | principle it follows
## Hierarchy               the levels and what they mean here; tree excerpt
## Asset types             per type: attributes with kind and unit; instances; gaps
## Naming and identity     the rules; identifiers kept per system
## Values                  what a value carries; time and quality
## Beyond the tree         relationship types with examples; views
## Implementation          per target environment: how the model lands there, with an excerpt
## Coverage and gaps       per source: mapped, unmapped, why; attributes without a signal
## Open questions          ordered by how much they block, each with who could answer
## Governance              who owns which part, how a change is proposed and reviewed, version rule
```

In the chat, keep it short: the headline numbers, the three design decisions most worth
challenging, and the open questions that block the first use case.

## When the user only wants a review

If a namespace or topic tree already exists, load it as a source, build the model it implies, and
run the same checks. Report where it breaks the principles (tags without an asset, the same thing
named two ways, units in names, a hierarchy that is really a list of systems), with examples from
the data, and what to change first.

## Reference files

- `references/standards.md`: which principle comes from which standard, the ISA-95 and ISO 14224
  level tables, and how to recognise naming conventions already in the data. Read before step 3.
- `references/model-format.md`: the `uns-model.json` format. Read before step 8.
- `references/projections.md`: how the model lands in MQTT, OPC UA, a historian or SQL store, a
  graph, and i3X- or AAS-style platforms, with the constraints of each. Read before steps 7 and 9.
