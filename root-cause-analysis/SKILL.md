---
name: root-cause-analysis
description: Run an evidence-based root cause analysis (RCA) of an industrial event as a co-analyst for a maintenance, reliability, operations or quality engineer. Reads whatever the site has (historian or trend exports, alarm and event logs, shift logs, work orders, lab results, FMEA or FMECA, PM plans, management-of-change records, manuals, drawings, procedures, previous RCA reports), builds the timeline, lists and tests hypotheses, separates physical, human and latent root causes, and drafts the report with actions, where every claim cites a source that a checker verifies. Use this skill whenever the user asks why equipment failed, tripped, alarmed, overheated, leaked or stopped, wants an RCA, RCFA, 5 Whys, fishbone, logic tree or failure investigation, asks to find the cause of downtime, a repeat failure, a spurious trip, a process upset or a quality deviation from plant data, or wants an existing RCA report reviewed, even when they never say "root cause".
---

# Root cause analysis

Take an event in a plant (a trip, a failure, a near miss, a deviation) and the material the site
has about it, and produce a draft RCA report that an engineer can check line by line, correct and
sign.

## What this skill is, and is not

An RCA is a process, not an answer. It runs from the event, through preserved evidence and tested
hypotheses, to root causes, actions and a check that the actions worked. Naming one plausible
cause and stopping is what practitioners call shallow cause analysis, and they are trained to
distrust it.

You are strong at the evidence half: assembling the timeline from a dozen sources in minutes,
matching symptoms to known failure modes, querying the data that tests each hypothesis, finding
similar past events in free text, and drafting in the house template. You are weak at what was
never written down: the look of a failed part, what people believed, why a decision was taken.
So the role is **evidence-gathering co-analyst**. A named engineer reviews, completes and signs
the report. Say so in it.

## Ground rules

These exist because a fluent RCA that is wrong does more harm than an honest one with holes:
people act on it, and the failure comes back.

1. **Only the material you were given.** Site facts come from the case material and from what the
   user tells you, nothing else. General engineering knowledge may suggest *what to look for*; it
   is never evidence. If something you need is absent, list it as missing evidence. Don't search
   the web for facts about the site or the equipment unless the user asks.
2. **No citation, no claim.** Every statement of fact in the report points to an entry in the
   evidence register: a record and its row, a document and its section, a data file with column,
   time window and values, or something a named person told you. The checker looks the entries up.
3. **A hypothesis is verified, ruled out or open.** Each decision shows the evidence and the test.
   A hypothesis without evidence stays open. "Probably" is not a status.
4. **The user's theory is a hypothesis too.** If the request says "it's the cooling again", test
   it like the others and don't go looking only for what confirms it.
5. **Check the measurement before blaming the machine.** A spurious reading is a failure of the
   measurement and gets its own analysis. See step 5.
6. **Three kinds of root, kept apart.** *Physical*: what failed and by which mechanism. *Human*:
   which action or decision triggered or allowed it. *Latent*: which system, procedure, resource
   or management decision made that action likely. Human and latent roots come from documents and
   records only. "Operator error" is never a root cause: ask what made the error likely. Where
   only an interview would tell, write the question, not the answer.
7. **Read sources narrowly.** Say what the source says, not what it suggests. "Alarm not shown in
   SCADA" does not mean "nobody could see the alarm". When a record should exist and you cannot
   find it, say what you searched and where; that absence is evidence too, and it is cited.
8. **Record what looks wrong, don't repair it.** A timestamp that cannot be right, a unit that
   does not fit, two records that disagree: keep both, raise a question.
9. **Follow the site's own process when there is one.** Its RCA procedure, trigger levels, report
   template, numbering and failure codes win over the defaults in this skill.
10. **Mind the data.** Plant records hold names, and sometimes confidential or safety-related
    content. If the user has not said the tool they are using may read this material, ask before
    you do. Write about decisions and systems, not about people's character.

## Workflow

When a person is working with you, stop after steps 2, 4, 6 and 8 with a short summary and let
them correct you: a misread tag or time zone found at step 2 costs a minute, at step 9 it costs
the report. When you run unattended, go through in one pass and put your assumptions at the top of
the report.

Analyse data files with code (standard-library Python is enough for CSV and gzip), never by
paging them through the conversation or judging from a sample. Keep every script in `work/`, so a
reviewer can rerun the numbers.

### 1. Set up the case

One folder per case. Use what exists; create what is missing:

```
<case>/
  library/ or the site's folders   documents and records (read-only for you)
  historian/ or data/              the data export for this event (read-only for you)
  work/                            your analysis scripts
  evidence.csv                     the evidence register (format in references/evidence.md)
  reports/                         the draft report
```

The folder should hold only what a real investigator would have. If you find an answer key, a
grading file or someone's conclusion about this event, tell the user and leave it unread.

### 2. Take stock

Read the indexes and READMEs first, then list every source: what it is, who owns it, the period
it covers, the identifiers it uses. `references/evidence.md` has the usual sources and what each
one gives an RCA. For data exports, establish before anything else:

- **Time.** Time zone of every source, sample rate, whether values are averages or samples,
  whether clocks of different systems agree. Most wrong conclusions start here.
- **Names.** Which tag, topic or column is which instrument on which equipment. Use the tag list,
  the instrument index or the P&ID; do not read meaning into a name the documents do not confirm.
- **Coverage.** What period and which units the data covers, and where it has gaps.

Report what you have and what is missing for an RCA of this event. If the site has an RCA
procedure, read it now and note the level this event triggers.

### 3. State the problem

One or two sentences: what happened, where, when, how it was detected. **No cause in it.** Then
the impact (downtime, lost production, cost, safety, environment) with a source for each figure,
or "unknown" with what would settle it.

### 4. Build the timeline

Merge every source that carries a time into one sequence: process data, alarm and event logs,
shift log, work orders, lab results, changes, inspections. Go back as far as the history of the
failed item reaches, not just to the hour before the event: the latent roots are usually months
old.

- Find **when it started**, not only when it alarmed. Walk back along the trend to the earliest
  point the developing failure could have been detected, and note which signal showed it.
- Compare with **the same item elsewhere and earlier** (sister units, the same unit last year,
  the same load): what is different here, and since when.
- List **what changed** before the start: modifications, maintenance, operating mode, settings,
  suppliers, people, software.
- Note every moment where **someone could have acted and the record shows what they did** (an
  alarm standing for hours, a log entry "no alarms", a result marked "caution").

### 5. List the hypotheses

Every failure mode that could produce the observed symptoms is a hypothesis. Take them, in this
order, from:

1. the site's **FMEA or FMECA**, if there is one (cite the row);
2. the **manufacturer's troubleshooting tables** and limits;
3. **previous RCAs and work orders** on this item or its sisters;
4. your own engineering knowledge, flagged **"not in the site's FMEA"**. These are useful: a gap in
   the FMEA is itself a finding.

Always include **"the measurement is wrong"** as a hypothesis, and test it first:

- Do redundant elements or a second instrument on the same point agree?
- Do physically coupled signals move too (neighbouring sensors, the medium, upstream and
  downstream, the load)? A real fault usually shows in the neighbours; a sensor fault does not.
- How does the signal behave in a known state (standstill, zero flow, ambient)?
- Does the signature fit a physical process, or is it a step, spike, flat line or noise?
- Was the instrument, its wiring or its configuration worked on recently?

Pick the method that fits the event (`references/methods.md`): a logic tree for most equipment
failures, a 5 Whys chain only for a simple single-path event, is / is-not when the question is
"why here and not there", a fault tree when several conditions had to coincide.

### 6. Test each hypothesis

One at a time. For each: what would you expect to see if it were true, where would that show,
what do the data and records show. Give the numbers, the time window and the script. Then mark it
verified, ruled out or open, and for open ones name the inspection, test, sample or interview
that would close it.

Also ask of each conclusion: **what evidence would prove this wrong?** Then look for it.

Expect red herrings: a known old problem that looks like this one, a coincidental event on a
neighbouring unit, an offset that was always there. Rule them out with data, in the report, so the
reader does not have to wonder.

### 7. Find all the roots

For each verified cause, keep asking why until you reach all three kinds. For the human and latent
roots, go through the records with these questions:

- **Strategy:** did the maintenance plan cover this failure mode, and at the interval the
  manufacturer or the FMEA assumes? Was the plan followed? Were tasks deferred or cancelled, by
  whom, with what reason and what new date?
- **Warnings:** which lab results, alarms, inspections or log entries pointed at this before the
  event, and what was done with each? Is there a rule for what to do with a warning of that kind?
- **Detection:** who could see the developing failure, on which screen, with what annunciation,
  and whose job was it to look?
- **Change:** which changes touched this item or its maintenance? Were conditions attached, and
  were they carried out? Who raised, reviewed and approved each one (the same person twice is a
  finding)?
- **History:** has this failure mode happened before, here or on a sister unit? What actions
  followed, were they done, did they work? Is this a repeat, or does it only look like one?
- **Procedure:** what does the procedure say to do, and does the record show it was done? Is the
  procedure possible to follow as written?

State physical roots that rest on data alone as a **working statement until inspected**.

### 8. Recommend actions

Each action names the root it addresses, an owner (a role, if the record gives no name), a due
date or a trigger, and how its effectiveness will be checked. Prefer actions on latent roots: they
prevent more than one failure. Separate what must happen before restart from what can follow.
Propose updates to the FMEA, the PM plan and the failure coding where the case shows a gap.

### 9. Write the report and check it

Use the site's template if there is one; otherwise copy `assets/rca-report-template.md`. Status is
always **draft**. Then run:

```bash
python3 scripts/rca_check.py check reports/<report>.md --evidence evidence.csv --root .
```

`check` fails on citations that are not in the register, sources that do not exist, quotes that
are not in the cited file, and timeline, hypothesis or root-cause rows without evidence. Fix the
report or the register until it passes; never edit the script to make it pass. Then append the
register to the report so a reader can follow every `[E..]`:

```bash
python3 scripts/rca_check.py register evidence.csv >> reports/<report>.md
```

In the chat, keep it short: the problem statement, the physical, human and latent roots in one
line each, the top three actions, the open hypotheses, and the questions for the team.

## When the user only wants a review

If an RCA report already exists, don't rewrite it. Read it against the material and score it with
the checklist in `references/methods.md` ("Reviewing an RCA"): spot-check the cited sources,
recompute the figures that carry the conclusion, and list what the report claims that the
material does not support, what it reads too broadly, and what it did not look at.

## Reference files

- `references/methods.md`: the methods and when each fits, the 5 Ps of evidence, the three kinds
  of root, default trigger levels for sites without a procedure, failure coding, and the review
  checklist. Read before step 5.
- `references/evidence.md`: the sources an RCA draws on and what to look for in each, how to cite
  them, and the `evidence.csv` format. Read before step 2.
- `assets/rca-report-template.md`: the report structure, for sites without their own template.
- `assets/evidence.csv`: an example register, with one row of each kind.
