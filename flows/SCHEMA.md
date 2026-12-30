# Flow data format

Every use case flow lives in one JSON file per line of business, in [`data/`](data/). The pages,
the SVG swimlanes and the interactive page are all generated from these files by
[`tools/build_flows.py`](tools/build_flows.py), so a fix in the data fixes every view at once.
`python3 flows/tools/build_flows.py --check` validates every rule below and fails if a generated
file is out of date.

The airline in every flow is **Sandline Air**, a fictional network carrier with one Gulf hub. Every
number is **illustrative** unless a line says otherwise.

## The one template

Each use case answers the same questions, so any two flows can be compared side by side:

| Field | Question it answers |
|---|---|
| `trigger` | What starts the flow? |
| `decision_owner` | Who owns the decision the model changes (one role)? |
| `actors` | Who else acts or decides, and what they do (`"Role: what they do"`) |
| `systems` | Operational systems touched (by type, never a vendor or real airline name) |
| `technique` | The model or optimiser, in a line |
| `stages` | The flow in time order, one stage per time horizon (see below) |
| `human_in_loop` | Where a person approves, overrides or can stop it |
| `fallback` | What runs when the model is down, stale or not trusted |
| `kpis` | 2 to 4 KPIs with an illustrative example value |
| `wrong_decision` | Cost of a false positive, cost of a false negative, which is costlier, and the threshold rule that follows |
| `guardrails` | Hard rules, regulation and controls |
| `links_to` | Other flows this one feeds or reads (by id) |

## Stages: one per time horizon

A stage is one decision point at one time horizon. **Different horizons need different targets and
different features**, so each stage states its own:

| Field | Meaning |
|---|---|
| `milestone` | Name of the moment, for example "Check-in open" (max 28 characters) |
| `horizon` | Human label, for example "T-24h to T-3h" (max 24) |
| `window_min` | `[start, end]` in minutes relative to the anchor (negative = before departure), or `null` for a business-clock flow |
| `actor` | Who acts at this stage |
| `event` | What happens, in a few words (max 48) |
| `systems` | Up to 3 systems read or written at this stage |
| `data_in` | Up to 4 data feeds that arrive by this stage |
| `features_known` | Up to 6 features that are **known at this horizon** |
| `not_yet_known` | Up to 4 features that are **not known yet** (using them in training is target leakage) |
| `model` | `null` for a non-model step, else `{"target": ..., "technique": ..., "score": ...}`: the label it predicts at this horizon, how, and what the score looks like |
| `gate` | `{"question": ..., "pass": ..., "fail": ...}`: the decision the score changes, with the action on each branch (question max 32, actions max 34) |
| `writes_back` | Up to 2 outputs written back into operational systems (`"System: what"`) |

`anchor` on a use case is `departure` (minutes from scheduled departure), `arrival` (from scheduled
arrival) or `business` (not tied to one flight; `window_min` is then `null`).

List items are capped at 70 characters so the swimlanes stay readable on a phone.

## Milestone scale used by the interactive page

| Label | Minutes from departure |
|---|---|
| Season ahead | -525600 (T-365d) |
| Booking opens | -475200 (T-330d) |
| T-30d | -43200 |
| T-72h | -4320 |
| T-24h (check-in opens) | -1440 |
| T-6h | -360 |
| T-120m | -120 |
| T-60m | -60 |
| T-45m (gate) | -45 |
| T-15m (door) | -15 |
| Off-block | 0 |
| Arrival (about T+7h) | 420 |
| T+24h | 1440 |
| T+30d | 43200 |
