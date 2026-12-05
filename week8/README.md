# Week 8 — Agentic BI

Datasets and assignments for Week 8.

← [Back to the course index](../README.md)

| Lecture | Topic | Outcome | CLO | 3C |
|---|---|---|---|---|
| **L15** | What an agent actually is, and why your star schema is the thing that makes one accurate | Say what an agent is without hand-waving — model, tools, context, stopping condition — and explain why the grain, the surrogate keys and the Unknown member decide whether one can answer at all | CLO5 | Competence |
| **L16** | Build a monitoring agent over PakFreight: four KPIs, one real move, and two traps that produce no wrong number at all | Build a read-only monitoring agent over a dimensional model, decompose a KPI move so the explanation reconciles exactly, and recognise an answer whose arithmetic is right and whose conclusion is not | CLO5 | Courage |

## The case

It is the first Monday in April. The PakFreight report pack has been live since
Week 7 — fourteen pages, forty users, filterable by mode, lane, status and
customer, refreshed nightly, **correct**.

In March it was opened twice, both times to screenshot a chart for somebody
else's deck.

Cost per kilogram moved from **8.3090 to 8.3820** — **+0.0730, +0.88%** — and
nobody said a word, because a dashboard answers questions somebody already
thought to ask, and only when somebody looks.

And underneath it, the part no filter reveals: **two of the three modes got
cheaper and the total still went up.** Rail's rate rose +0.6634 per kg while
Marine fell 0.3017 and Road fell 0.8014.

The week's spine is **pull versus push**. A dashboard shows. An agent notices.

No setup needed — the data is already in `assignments/data/`.

## Contents

| Path | What it is |
|---|---|
| `assignments/TASKS.md` | Six tasks, the rules, the expected results and the marking bands |
| `assignments/data/PakFreight_W8_AgentLab_STUDENT.xlsx` | **Start here.** The brief, the scorecard, the data dictionary and twelve checks |
| `assignments/data/FactShipment_March.csv` | **1,200 rows, 17,542,050 kg.** Week 6's verified deliverable. The warehouse your agent watches |
| `assignments/data/FactShipment_Feb.csv` | **34 rows, 578,650 kg.** Week 2's one number, as a fact table |
| `assignments/data/dims/*.csv` | The conformed star carried forward — `DimMode` 4, `DimRoute` 21, `DimCity` 15, `DimStatus` 4, `DimDate` 90, `DimCustomer` 41, Unknown members included |
| `assignments/data/load_audit.csv` | **Week 6's ladder:** extracted, rejected, removed, loaded. The reject-rate denominator is not in the fact table |
| `assignments/data/measures.yaml` | **The semantic layer contract — deliberately half-written.** Two measures given, two are yours |
| `assignments/data/kpi_scorecard_TEMPLATE.csv` | Four rows to fill in and hand back |
| `assignments/W8_QuickCheck_12marks.md` | Six questions, 12 marks, 15 minutes, paper, in class, closed book |

`agent.py`, `kpi_scorecard.csv`, `agent_log.md` and `exception_report.md` are
deliberately **not** here. Producing all four is the week.

> Nothing this week asks you to load anything. February and March are handed
> over **already verified**, so nobody is blocked by last week. The teacher key,
> the generator, the file-level verifier and the quick-check answers are not in
> this repository — `.gitignore` blocks `*TEACHER*`, `*_KEY*` and `*ANSWER*`
> from ever being committed here.

## Assignments

| Task | Covers | Band |
|---|---|---|
| T1 | The tool registry — four tools, read-only enforced | Setup & hygiene |
| T2 | The scorecard — four KPIs, four states, two measures you write yourself | The scorecard |
| T3 | The loop — observe, then decompose, turn two depending on turn one | The decomposition |
| T4 | Separate mix from rate, and make them reconcile to the move | The decomposition |
| T5 | **The volume floor, and the claim it takes away from you** | The honesty |
| T6 | **The honest report — and the kilograms you could not place** | The honesty |

| Band | Marks |
|---|---|
| Setup & hygiene | 5 |
| The scorecard | 5 |
| The decomposition | 5 |
| The honesty | 5 |
| **Lab total** | **20** |
| Bonus — a model chose the decomposition, per the log | **+2**, reported separately, never added to the twenty |
| Paper quick check | 12 |

Full brief in [`assignments/TASKS.md`](assignments/TASKS.md).

**Individual work.** Python, pandas or plain `csv` — your choice. Power BI is
fine for the scorecard; the loop has to be code, because the loop is what is
being marked.

**No API key is needed for full marks, and having one earns none.** What is
marked is the loop, the tools, the arithmetic and the honesty.

## What makes this week different

**The loop is the deliverable, not the output.** A scheduled pipeline runs the
same steps in the same order every night. An agent chooses its second call
*because* of what its first one returned. `agent.py` is submitted, not just
what it printed.

**Your warehouse is the accuracy ceiling.** Every bound on this week's answers
is a decision already made and already marked: Week 3's grain and surrogate
keys, Week 5's conformed cities, Week 6's Unknown member at `-1`, Week 6's
reject ladder. Nothing an agent does repairs any of them.

**The correct deliverable includes a refusal.** This is the first week in this
course where declining to make a claim earns a full band, and making it earns
none of it.

## The agent you are building

```
  THE REGISTRY                 THE LOOP                      THE OUTPUT

  read_schema()        ─┐   observe   cost/kg moved      ┌─► kpi_scorecard.csv
  query_measure()      ─┼─►           +0.0730 /kg        │     4 KPIs · 4 states
    reads measures.yaml │   decompose by mode            ├─► agent_log.md
    joins LEFT          │             rate +0.1243       │     every call, in order
    floor = 10          │             mix  −0.0513       ├─► exception_report.md
  run_sql(SELECT only) ─┤             sum  +0.0730       │     breach · cause ·
  write_file()         ─┘   stop      no lane clears     │     what it could not
                                      the floor          └─►   establish
```

**The floor lives in `query_measure`, not in the agent's instructions.** In the
instructions it is a request a model reasoning hard about a question will talk
itself past. In the tool, the lane claim is simply unavailable, and the only
move left is to report that it is unavailable.

## Expected results

Every figure was derived from the committed files and asserted before this
brief was written — once against the generated tables, and again by re-reading
`data/*.csv` the way a student's pipeline reads them. The full set, grouped by
the task it belongs to, is in `TASKS.md`.

| Check | Expected |
|---|---|
| March rows / kilograms / cost | **1,200** · **17,542,050 kg** · **PKR 147,037,000** |
| February rows / kilograms / cost | **34** · **578,650 kg** · **PKR 4,808,000** |
| Cost per kg, `SUM` over `SUM` — Feb / Mar | **8.3090** / **8.3820** |
| The move | **+0.0730 per kg (+0.88%)** |
| … as the mean of each row's ratio — **the wrong measure** | **7.7456** |
| The Week 6 ladder | **1,284 = 1,200 + 24 + 60** |
| **Rate effect / mix effect / their sum** | **+0.1243** / **−0.0513** / **+0.0730** |
| Rows with no resolvable lane (`RouteKey = -1`) | **14** — **195,150 kg**, PKR 1,649,500 |
| Rows with no recognised status (`StatusKey = -1`) | **7** — a different axis |
| **Overlap between the two** | **0** |
| Credit notes (negative cost) | **3** — 33,500 kg, PKR −283,000 |
| `INNER JOIN DimRoute`: cost per kg, and the kilograms it drops | **8.3812** — and **195,150 kg** |
| February lanes / carrying exactly one shipment | **20** / **13** |
| Top riser with no floor | **Lahore → Gujranwala, +3.2175**, off **1** shipment |
| **Lanes clearing a 10-shipment floor in both months** | **0** |
| Scorecard: cost/kg · delayed · unknown-key · reject | **8.3820 AMBER** · **10.4167% AMBER** · **1.7500% RED** · **1.8692% GREEN** |

## The four defects that flip a verdict

Each is planted at an exact count, and each changes a **colour** rather than
merely a number — a defect that moves a figure without changing a state teaches
nothing.

| Mistake | Correct | Reported | Verdict |
|---|---|---|---|
| Credit notes dropped as if they were faults | 8.3820 | **8.4142** | AMBER → **RED** |
| Unknown-status rows counted as Delayed | 10.4167% | **11.0000%** | AMBER → **RED** |
| Only route unknowns reported, statuses forgotten | 1.7500% | **1.1667%** | RED → **AMBER** |
| Duplicates counted as rejects | 1.8692% | **6.5421%** | GREEN → **RED** |

The cost-per-kg thresholds are 8.35 and 8.40 for exactly this reason: the
credit notes move the number only from 8.3820 to 8.4142, so the threshold had
to be chosen with that magnitude already in hand.

## The two traps that produce no wrong number at all

These are the week. Both reconcile perfectly and no test catches either.

| | What a confident agent says | Why it does not stand |
|---|---|---|
| 1 | *"Road drove the rise, contributing +0.6645/kg"* | Road got **0.8014/kg cheaper**. It contributes only because its share of tonnage rose **10.9 points**. `share × rate` fuses two causes into one column |
| 2 | *"Lahore → Gujranwala rose +3.2175/kg"* | Off **one** February shipment. **13 of 20** February lanes carry exactly one. No lane clears a 10-shipment floor in both months, so lane-level attribution is **not supportable** |

## The sentence to get right

March has **14** rows with `RouteKey = -1` and **7** with `StatusKey = -1`, and
**no row has both**. So *"21 rows could not be attributed to a lane"* is wrong:
fourteen could not be placed on a lane, and seven could not be classified by
status while having perfectly good lanes. Two failures, two axes, and adding
them produces a number that describes neither.

## Carried forward

- **Week 3's grain and surrogate keys** — the agent can only answer "by mode"
  because `ModeKey` joins and `ModeName` reads. Nothing else does.
- **Week 5's conformed cities** — 23 raw strings folded into 14 is why a lane
  total means anything at all.
- **Week 6's Unknown member at `-1`** — it exists so the agent can state the
  gap. Delete those rows instead and the gap becomes invisible, which is the
  whole of T6.
- **Week 6's reject ladder** — `1,284 = 1,200 + 24 + 60`, and the reject-rate
  denominator is the one KPI whose input is not in the fact table.
- **Week 7's drill-down** — turns 3 and 4 are OLAP navigation, except nobody
  clicked anything.

## Teacher material

The generator, the deck, the teacher key, the file-level verifier and the
quick-check answers are **not** in this repository, and `.gitignore` blocks
`*TEACHER*`, `*_KEY*` and `*ANSWER*` from ever being committed here. The four
planted defects are recoverable from the Expected results table above, which is
why that table gives confirmations rather than mechanisms.

## One sentence to leave with

An agent does not make a bad warehouse useful. It makes a bad warehouse
**articulate** — and everything you were marked on for seven weeks is what
stands between those two outcomes.
