# RCA methods and conventions

A summary for the skill, not a replacement for the standards or for a site's own procedure. The
terms follow common practice in maintenance and reliability engineering: the PROACT method
(Reliability Center Inc.) for the 5 Ps and the three kinds of root, IEC 62740 for RCA in general,
IEC 60812 for FMEA, IEC 61025 for fault tree analysis, SAE JA1011 for RCM, ISO 14224 for failure
coding. **This summary has not been reviewed against the standards themselves.** Where the site's
procedure says something else, the site's procedure wins.

## The process

Define the event → preserve evidence → build the timeline → list hypotheses → verify or rule out
each → find physical, human and latent roots → act → verify that the actions worked → feed what
was learned back into the FMEA and the maintenance plan.

An RCA is finished only when its actions are done and shown to work. The skill covers the part up
to the draft report; say in the report which steps remain with the team.

## Methods and when to use them

| Method | Good for | Watch out |
| --- | --- | --- |
| Timeline / sequence of events | Every RCA; reconstructing what happened when | Needs time-synchronised sources; check time zones first |
| Logic tree (cause-and-effect tree) | The main tool for equipment failures: event → modes → hypotheses, each verified or ruled out | Every branch needs a verdict with evidence |
| 5 Whys | Simple events with one causal chain; quick analyses | Follows one path; easily ends at an opinion or a person |
| Fishbone (Ishikawa) | Opening up the cause space with a team, by category | Lists possibilities, proves nothing |
| Is / is-not | "Why this unit and not that one, why now and not before" | Needs good comparison data |
| Fault tree analysis | Events that need several conditions together (AND / OR) | Heavy; mostly for safety-critical systems |
| Change analysis | Failures soon after a modification, a maintenance job or a change in operation | Needs a reliable record of changes |

A common sequence: timeline first, then a logic tree on the hypotheses, with is / is-not as the
test for individual branches.

## Evidence: the 5 Ps

| P | What | What the skill can do |
| --- | --- | --- |
| Parts | Failed parts, oil and product samples, debris | Nothing directly. List what should be kept, uncleaned, and what to examine |
| Position | Where things were found, photos, settings as found | Read photos and as-found records if supplied |
| People | Statements from those present, same shift | Prepare the questions. Never write the answers |
| Paper | Trends, alarm and event logs, work orders, procedures, shift logs, lab results | The skill's main ground |
| Paradigms | What people assumed ("we always restart after a trip") | Notice them where a record shows one; ask about the rest |

Data is overwritten: many control systems keep only hours or days of high-resolution trends. If
the event is recent and exports are missing, say which ones to pull now.

## Three kinds of root cause

- **Physical root:** the tangible failure and its mechanism (a wiped bearing pad from oil-film
  breakdown, a plugged strainer).
- **Human root:** the decision or action that triggered or allowed the physical root (an oil
  change cancelled, a warning result filed without action).
- **Latent root:** the organisational system behind that decision (no rule for what to do with a
  warning result, a PM interval stretched to save cost, an alarm with no owner, a change approved
  by the person who raised it).

Stopping at the physical root is failure analysis, not RCA. Stopping at "operator error" is blame;
it also ends people's willingness to take part in the next RCA.

## After a failure, walk back along the P-F curve

For one failure mode, P is the earliest point where the developing failure can be detected and F
is where the item can no longer do its job. In an RCA, ask in reverse: when was P, which signal or
result showed it, who could see it, and why did nobody act in the interval. The answers are
usually latent roots.

## Levels and triggers

Sites set triggers so that the effort fits the loss. Use the site's. Only when the site has none,
propose a level with this default and say in the report that it is the skill's default, not site
policy:

| Level | Typical trigger | Typical form |
| --- | --- | --- |
| Log only | Short unplanned stop, no safety or environmental effect | Entry in the shift log and the work order |
| Quick RCA | A stop of hours, a moderate repair cost, a protection trip | Timeline and 5 Whys, by the engineer with those involved |
| Team RCA | A stop of a day or more, a high repair cost, any safety or environmental event, or the same failure mode on the same item twice within a set period | Led by a reliability engineer, with maintenance, operations, instrumentation and the manufacturer where needed; full logic tree |

A spurious trip (the equipment was healthy) is a failure of the measurement or of the decision,
and is analysed like any other event.

## FMEA as the map

An FMEA or FMECA row reads: item and function → functional failure → failure mode → mechanism and
causes → effects → detection → risk rating → task. For the RCA it gives the hypothesis list and,
in the detection column, the signals that test each one. What the RCA learns goes back: a failure
mode the FMEA missed, a detection rating that assumed a task nobody does, a task interval that did
not hold.

## Failure coding

Work orders become analysable when a failure is coded on three separate layers (ISO 14224 style):

- **Failure mode:** what was observed (overheating, vibration, external leakage, abnormal
  instrument reading, plugged, spurious stop).
- **Failure mechanism:** the physical process (wear, fatigue, corrosion, overheating, blockage,
  faulty signal).
- **Failure cause:** why the mechanism occurred (design, fabrication or installation, operation,
  maintenance, management).

Use the site's code list. In practice coding is often missing or wrong and the history is in free
text: read the text, and propose the codes for this event.

## Reviewing an RCA

Score each item 0 (missing or wrong), 1 (partly) or 2 (sound, with evidence that holds):

1. Problem statement: what, where, when, how detected; no cause in it.
2. Timeline: from the data and the records, reaching back far enough, times consistent.
3. Hypotheses: the plausible failure modes are all there, including a measurement fault.
4. Each hypothesis verified or ruled out with evidence that actually tests it; open ones say what
   would close them.
5. Physical root, with mechanism, and marked provisional if nothing was inspected.
6. Human roots: decisions and actions, from records, without blame.
7. Latent roots: the systems behind those decisions.
8. Actions: specific, each tied to a root, with owner, date and effectiveness check.
9. Evidence discipline: claims cite sources precisely; nothing invented; sources not read more
   broadly than they say.
10. Red herrings and look-alike earlier events handled explicitly.

Then list, separately: claims the material does not support, figures you recomputed and whether
they matched, and what the report did not look at.
