# itot-skills

Collection of Skills relevant for the IT/OT domain.

A skill is a folder of instructions, reference material and scripts that teaches an AI assistant
how to do one kind of job well. The skills here follow the `SKILL.md` format used by Claude.

## Skills

| Skill | What it does | Status |
| --- | --- | --- |
| [`asset-centric-uns`](asset-centric-uns/SKILL.md) | Designs an asset-centric Unified Namespace from any set of industrial data (tag lists, OPC UA dumps, topic lists, asset registers, documents). It builds one model of assets, types, attributes and relationships, maps every source signal to it, and generates the structure for an MQTT broker, OPC UA, a historian and a graph. Every entry cites its source, and a checker refuses invented ones | Draft. Tried on one data set. The summary of the standards in `references/standards.md` still needs a review against the standards themselves |
| [`root-cause-analysis`](root-cause-analysis/SKILL.md) | Runs an evidence-based root cause analysis of an industrial event as a co-analyst for an engineer. From trend exports, alarm and shift logs, work orders, lab results, the FMEA, change records, manuals and earlier RCAs it builds the timeline, tests each hypothesis, separates physical, human and latent roots and drafts the report with actions. Every claim cites an entry in an evidence register, and a checker looks the entries up | Draft. Generalised from one training case (a hydro turbine bearing); not yet tried on another data set. The summary of methods in `references/methods.md` still needs a review against the standards themselves |

## Use a skill

Each skill is in the repo twice:

- **`dist/<name>.skill`**: the packaged skill, one file. Download it and add it where you manage
  your skills in Claude.
- **`<name>/`**: the same content as editable files. Tools that read skills from a folder (Claude
  Code, for example, from a `skills` directory) can use this folder as it is.

Then ask for what the skill does, in your own words: *"Here is our tag export and the asset
register. Propose a unified namespace."*

## Change a skill

1. Edit the files in the skill's folder. `SKILL.md` is the entry point; it says when to read the
   files in `references/` and when to run the ones in `scripts/`.
2. Rebuild the package and commit both:

   ```bash
   python3 package.py asset-centric-uns
   ```

3. `python3 package.py --check --all` tells you whether every package in `dist/` matches its folder.

The build is reproducible, so an unchanged skill gives an unchanged file.

## Layout

```
<name>/              one folder per skill
  SKILL.md           name, description (when to use it) and the instructions
  references/        material the skill reads when it needs it
  scripts/           code the skill runs
  assets/            files the skill uses or shows as examples
dist/<name>.skill    the packaged skill, built by package.py
package.py           builds and checks the packages (Python standard library only)
```

## Licence

MIT, see [LICENSE](LICENSE). The skills are provided as they are: what they propose is a draft
for people to review, not a design to implement unchecked.
