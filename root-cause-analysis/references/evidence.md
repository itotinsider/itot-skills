# Evidence: sources, citations and the register

## The sources an RCA draws on

An RCA pulls evidence from a dozen sources that rarely live in one system. Not every site has all
of them; say which are missing.

| Source | Usual owner | What it gives the RCA | Look for |
| --- | --- | --- | --- |
| Asset register / hierarchy | Maintenance | Which unit and maintainable item; serials; criticality | Notes on concessions, deviations accepted at repair, non-standard parts |
| Manufacturer's manual, service bulletins | Manufacturer | Design limits, alarm and trip settings, troubleshooting tables, recommended maintenance | Where the site's settings or intervals differ from the recommendation |
| Drawings, P&IDs, schematics, instrument index | Engineering | How the system is built; what can affect what; which tag is which instrument | Which instrument feeds protection, which only indicates |
| Historian or trend export | Operations / IT-OT | What the process and the machine did before, during and after | Time zone, sample rate, averaging, gaps, quality flags |
| Alarm and event logs | Operations | Sequence of events, operator actions, trips | Alarms standing unacknowledged; which system raised them and where they are shown |
| Shift log | Operations | Context nobody recorded elsewhere | Entries that contradict the data; handover remarks; "as usual" |
| Work orders (CMMS) | Maintenance | What was done, when, by whom; failure codes; deferred and cancelled work | Free text; tasks postponed without a new date; follow-ups that were never raised |
| PM plan, inspection records | Maintenance / reliability | Whether the strategy covered the failure mode and was followed | Intervals against the manufacturer's and the FMEA's assumptions |
| Lab results (oil, water, product), vibration surveys | Reliability / contractors | Slow degradation | The trend over years, the lab's recommendation, what was done with it |
| FMEA / FMECA, RCM records | Reliability | Known failure modes and how each should be detected | Assumptions in the ratings; rows under review |
| Management-of-change register | Engineering | Modifications and changed intervals | Conditions attached and whether they were met; who raised and who approved |
| Procedures, operating instructions | Operations / maintenance | What should have been done | Whether the record shows it was done; whether it can be done as written |
| Previous RCA reports | Reliability | Repeat failures; earlier actions and their status | Whether this event is a repeat or only resembles one |
| Batch, quality, production records | Production / quality | What was being made, at what rate, with which material | Changes of product, supplier or recipe near the start |

## How to cite

Cite so that a reviewer can find the place in under a minute.

| Kind of source | A good citation |
| --- | --- |
| Record in a table (work order, lab sample, register row) | File, the row's id, and the exact text you rely on |
| Document (manual, procedure, earlier RCA) | File, section or page, and the exact text you rely on |
| Process data | File, column or tag, time window, the values (min, max, mean or the series), and the script that computed them |
| Something not found | The files searched and the search (id, keyword, period) |
| Something a person told you in the conversation | Who, when, and their words |

## The evidence register: `evidence.csv`

One row per piece of evidence. The report cites rows as `[E1]`, `[E2]`. Columns:

| Column | Content |
| --- | --- |
| `id` | `E` and a number, unique |
| `kind` | `record`, `document`, `data`, `absence`, `statement` |
| `source` | Path of the file, relative to the case folder. For `absence`, the files searched, separated by `;`. For `statement`, who said it and when |
| `locator` | Row id, section or page; for `data` the column or tag and the time window; for `absence` what was searched for |
| `quote` | For `record` and `document`: the exact text from the source, short. The checker looks it up. Empty for the other kinds |
| `script` | For `data`: the script in `work/` that produced the values. Optional for `absence` |
| `shows` | One sentence: what this evidence establishes, with the values. Say no more than the source says |

Rules the checker enforces:

- every `source` file exists (not for `statement`);
- for `record` and `document`, the `quote` occurs in the source file (white space ignored). PDFs
  and other binary files cannot be searched: the checker lists them as "not verified", and the
  report must say so, so that a person spot-checks them;
- for `data`, the `script` exists and `locator` is filled in;
- every `[E..]` in the report is in the register; entries never cited are listed as a warning.

Write the register as you go, not at the end: an entry made when you read the source has the
right row id and the exact words.
