# What to take from which standard

None of these standards is "the UNS standard". Each solved one part of the problem. Take the
principle, name it in the proposal's design decisions, and don't claim conformance: a proposal
that follows the ISA-95 equipment levels is not an ISA-95 implementation. This file summarises the
ideas; for normative wording, the standard itself is the source.

## Contents

1. The principles, by standard
2. ISA-95 equipment levels
3. ISO 14224 taxonomy levels
4. Attribute kinds
5. Naming conventions you may find in the data
6. What not to do with standards

## 1. The principles, by standard

| Standard | What it is | Take this | Leave this |
| --- | --- | --- | --- |
| **ISA-95 / IEC 62264** | Models for integrating enterprise and control systems | The role-based **equipment hierarchy** and its level names. **Equipment class versus equipment.** **Equipment (the role) versus physical asset (the serial-numbered thing).** | The full object model (operations schedules, personnel, material lots) unless the use case needs it. Start with equipment |
| **ISA-88 / IEC 61512** | Batch control | The lower levels for batch plants: unit, **equipment module, control module** | Recipes and procedural models, unless batch data is in scope |
| **ISO 14224** | Reliability and maintenance data for equipment | The **taxonomy below the plant** (equipment unit, subunit, maintainable item), **boundary definitions** (what belongs to the pump), failure mode coding | Its upper levels duplicate ISA-95's: pick one for the top |
| **OPC UA** | Information modelling and data access | **Types and instances** (object types, variables). Hierarchical versus non-hierarchical **references**. A value always travels with **status and source timestamp**. Engineering unit and range as properties of an analog value. Companion specifications as a source of ready-made types | Modelling everything as a server address space: that is one projection |
| **Asset Administration Shell** | A standardised digital representation of an asset | **Type versus instance** assets. **Submodels**: facets of one asset kept apart (nameplate, technical data, operational data, maintenance). **Semantic ids**: an attribute points to a shared definition (ECLASS, IEC CDD) instead of relying on its name. Globally unique ids | One heavy shell per asset as the working format |
| **DTDL** | A JSON-LD language for twin models | The split of an asset's contents into **property** (slow, descriptive), **telemetry** (a stream), **command**, **relationship** and **component**. Versioned type ids | Its tie to particular cloud services |
| **i3X (CESMII)** | A common API for contextual manufacturing information | The test for a finished model: can a client **list the types, list the instances, follow hierarchical and non-hierarchical relationships, and read current and historical values** through one interface? | It is an API, not a file format or a naming scheme |
| **B2MML** | ISA-95 as XML and JSON schemas | The exchange format when a model has to go to an ERP or MES that speaks it | As a design tool: it is for messages |
| **Property graphs (GQL)** | Nodes, typed relationships, properties on both | The shape of the canonical model: **the hierarchy is one relationship type among several** | Nothing: it carries no industrial vocabulary, which is why the rest of this table exists |

Three ideas come back in almost every row, and they are the core of this skill:

1. **Type and instance.** Define what a kind of thing tells you once.
2. **Role and physical thing.** Structure by role; record the physical asset on it.
3. **Hierarchy plus relationships.** A tree to navigate, a graph to answer questions.

## 2. ISA-95 equipment levels

Use these as the starting point for the hierarchy, with the names that fit the kind of production.

| Level | Batch | Continuous | Discrete | Storage |
| --- | --- | --- | --- | --- |
| Enterprise | Enterprise | Enterprise | Enterprise | Enterprise |
| Site | Site | Site | Site | Site |
| Area | Area | Area | Area | Area |
| Work center | Process cell | Production unit | Production line | Storage zone |
| Work unit | Unit | Unit | Work cell | Storage unit |
| Below (ISA-88) | Equipment module, control module | Equipment module, control module | (station, device: site practice) | |

Practical points:

- Sites rarely fit perfectly. A plant can have batch and continuous areas side by side: use the
  right names per area, and say so.
- "Area" is the level people fight over: physical area, department or process stage. Ask which
  one the organisation actually manages by. If you can't ask, take what the asset register or the
  existing names use, and flag it.
- Skip a level only if every source skips it. Otherwise a later site that needs it breaks the
  structure.
- Utilities and shared systems (steam, cooling water, compressed air) serve several lines. Give
  them their own place in the hierarchy and link the users with a relationship. Don't copy them
  under every line.
- A fleet seen by its maker is organised differently: customer, site, asset serial. That is a
  second view of the same assets, not a different model.

## 3. ISO 14224 taxonomy levels

Use the lower levels when maintenance and reliability data are in scope. An asset register that
has a column with values such as "Equipment unit", "Subunit" and "Maintainable item" follows it.

| Level | Name | Example |
| --- | --- | --- |
| 1 | Industry | Petroleum, power |
| 2 | Business category | Upstream, generation |
| 3 | Installation category | Platform, power plant |
| 4 | Plant / unit category | Process unit |
| 5 | Section / system | Compression, cooling water |
| 6 | Equipment unit (class) | Pump, turbine |
| 7 | Subunit | Lubrication system |
| 8 | Component / maintainable item | Bearing, seal |
| 9 | Part | Bearing pad |

Levels 1 to 5 describe where the equipment is used, levels 6 to 9 the equipment itself. Join the
two standards at the equipment unit: ISA-95 levels above it, ISO 14224 levels below it. The
**boundary definition** matters more than the level names: decide and write down what belongs to
an equipment unit (is the motor part of the pump? the instrumentation?), because failure and
performance data only compare when the boundaries are the same.

## 4. Attribute kinds

One list, used for every type. It merges what OPC UA, DTDL and control practice distinguish.

| Kind | What | Typical behaviour |
| --- | --- | --- |
| `measurement` | A value from a sensor or an analyser | Stream; has a unit and usually a range |
| `setpoint` | A target value given to a controller | Changes rarely; readable, sometimes writable |
| `state` | A discrete condition: running, mode, position, alarm state | Changes on events; an enumeration, listed in the type |
| `command` | A request to act: start, stop, reset | Write-only; never retained or replayed |
| `parameter` | Configuration or nameplate data: rated power, serial, limits | Static or slow; belongs in the model or in metadata |
| `calculated` | A value derived from others: KPI, total, efficiency | Name the inputs and the formula's owner |
| `event` | Something that happened, with its own payload | Not a current value; never retained as one |

## 5. Naming conventions you may find in the data

Recognise them, keep them as identifiers, and use them as evidence for structure. Don't translate
them away: people on site search by these names.

| Convention | Looks like | What it encodes |
| --- | --- | --- |
| **ISA-5.1** instrument tags | `FIC-101`, `TT-2045A`, `PDI-x01` | Measured variable and function in the letters (F flow, T temperature, P pressure, L level; I indicate, C control, T transmit), then a loop number, sometimes an area prefix |
| **KKS** (power plants) | `02MAA10CF001` | Unit, system (three letters), counter, equipment and component codes |
| **IEC 81346** reference designations | `=A1+B2-M1` | Function (`=`), location (`+`) and product (`-`) aspects of the same object |
| Functional locations (CMMS) | `CCD-U1-BRG-TGB` | A site-defined hierarchy in the segments |
| Embedded paths | `Oven_HeatingZone01_TemperatureTop`, `L15.B1.T01A.PV` | Area, equipment and measurement joined by a separator |
| Suffix conventions | `.PV`, `.SP`, `.OP`, `_CMD`, `_STS` | The attribute kind: process value, setpoint, output, command, status |

When names embed structure, the structure is *derived*, not stated: cite the names and say which
positions you read as what. Check the reading against a second source if there is one.

## 6. What not to do with standards

- **Don't pick a standard and force the data in.** A rigid, full ISA-95 model is not needed in
  every situation. Use the principles the use case needs.
- **Don't mix level names from two standards at the same level.** Choose, and map the other in
  the proposal.
- **Don't confuse the transport with the model.** MQTT, Sparkplug and OPC UA carry a model; they
  don't replace the work of making one.
- **Don't promise interoperability.** Following the same principles makes mapping to an AAS, an
  OPC UA companion specification or an i3X-capable platform straightforward. It does not make
  the model conformant with any of them.
