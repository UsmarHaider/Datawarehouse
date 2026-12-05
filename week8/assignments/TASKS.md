# Week 8 — Assignments: Agentic BI

Six tasks covering **Lecture 15** (what an agent actually is, and why your star
schema is the thing that makes one accurate) and **Lecture 16** (build a
monitoring agent over PakFreight: four KPIs, one real move, and two traps that
produce no wrong number at all).

| | |
|---|---|
| **L15** | Say what an agent is without hand-waving — model, tools, context, stopping condition — and explain why the grain, the surrogate keys and the Unknown member decide whether one can answer at all — **CLO5 · Competence** |
| **L16** | Build a read-only monitoring agent over a dimensional model, decompose a KPI move so the explanation reconciles to the move exactly, and recognise an answer whose arithmetic is right and whose conclusion is not — **CLO5 · Courage** |

**You already know the right answers to this data.** February is Week 2's one
number as a fact table. March is Week 6's verified deliverable, 1,200 rows,
already reconciled. Nothing here asks you to load anything. That is exactly
what makes an agent markable: every claim it makes can be checked against a
file you have had for weeks.

**No API key is needed for full marks, and having one earns none.** What is
marked is the loop, the tools, the arithmetic and the honesty.

---

## The case

It is the first Monday in April. The PakFreight report pack has been live since
Week 7 — fourteen pages, forty users, filterable by mode, lane, status and
customer, refreshed nightly, correct.

In March it was opened twice. Both times to screenshot a chart for somebody
else's deck.

Here is what it was showing the whole time, on page four:

| | February | March |
|---|---|---|
| Rows | 34 | 1,200 |
| Kilograms | 578,650 | 17,542,050 |
| Freight cost | PKR 4,808,000 | PKR 147,037,000 |
| **Cost per kilogram** | **8.3090** | **8.3820** |

Cost per kilogram moved **+0.0730 (+0.88%)** and nobody said a word about it,
because a dashboard answers questions somebody already thought to ask, and only
when somebody looks.

Then it gets worse. Look at the three modes:

| Mode | Share of kg | PKR per kg | Rate change |
|---|---|---|---|
| Rail | 51.02% → 51.01% | 8.7553 → 9.4187 | **+0.6634** |
| Marine | 35.69% → 24.79% | 7.8354 → 7.5337 | −0.3017 |
| Road | 13.29% → 24.20% | 7.8674 → 7.0659 | −0.8014 |

**Two of the three modes got cheaper and the total still went up.** No page of
the report pack says so, no filter reveals it, and no reader was ever going to
find it by clicking.

Your job this week is the thing the warehouse cannot do for itself: **notice.**

---

## What is different about this week

Every week so far has been **pull**. You built something that answers a
question when a person asks it. This week is **push**: something that watches a
number, notices a breach, drills the dimensions to find the slice that caused
it, writes the explanation, and then — the part the marks are really for —
states what it could not establish.

Three things follow from that, and all three are new.

**The loop is the deliverable, not the output.** A scheduled pipeline runs the
same steps in the same order every night. An agent chooses its second call
*because* of what its first call returned. You submit `agent.py`, not just its
answer, because a correct answer reached by a fixed script is not an agent and
is not what L15 is about.

**Your warehouse is the accuracy ceiling.** An agent cannot be more accurate
than the model underneath it. Every bound on this week's answers is a decision
you already made and were already marked on: Week 3's grain, Week 3's surrogate
keys, Week 5's conformed cities, Week 6's Unknown member at `-1`, Week 6's
reject ladder. Nothing an agent does repairs any of them.

**Two of this week's wrong answers are not wrong numbers.** They reconcile
exactly. They pass every assertion you can write. They are still not
explanations, and saying so is worth more marks than producing them. This is
the first week in this course where the correct deliverable includes a refusal.

| Task | Covers | Band |
|---|---|---|
| **T1** | The tool registry — four tools, read-only enforced | Setup & hygiene |
| **T2** | The scorecard — four KPIs, four states, two measures you write yourself | The scorecard |
| **T3** | The loop — observe, then decompose, with turn two depending on turn one | The decomposition |
| **T4** | Separate mix from rate, and make them reconcile to the move | The decomposition |
| **T5** | **The volume floor, and the claim it takes away from you** | The honesty |
| **T6** | **The honest report — the breach, the cause, and the kilograms you could not place** | The honesty |

| Band | Marks | What it takes |
|---|---|---|
| Setup & hygiene | 5 | Four tools, read-only enforced, the log written as you go |
| The scorecard | 5 | Four KPIs, four correct states |
| The decomposition | 5 | Mix and rate separated, summing to the move, asserted |
| The honesty | 5 | Floor in the tool, stop fires, no lane named, kilograms stated |
| | **20** | |
| Bonus — the model | **+2** | A language model chose the decomposition, per the log. **Reported in its own column and never added to the twenty** |

Plus **12 marks** for the paper quick check, done individually in class.

**Individual work.** Python, pandas, plain `csv` — your choice. Power BI is
fine for the scorecard if you prefer it, but the loop has to be code, because a
loop is the thing being marked.

---

## Setup

The data is already in `data/`. Nothing to generate, nothing to load.

| File | Rows | What it is |
|---|---|---|
| `PakFreight_W8_AgentLab_STUDENT.xlsx` | — | **Start here.** The brief, the scorecard to fill, the data dictionary and the twelve checks |
| `FactShipment_March.csv` | **1,200** | March, exactly as Week 6 loaded it. Contains the Unknown members and the credit notes. **This is the warehouse your agent watches — do not clean it** |
| `FactShipment_Feb.csv` | **34** | February's star, byte-compatible with the Week 7 carry-forward file you already have. `CustomerKey` is `-1` throughout; the registry is a Week 6 artefact |
| `dims/DimMode.csv` | 4 | Conformed. `ModeKey` joins, `ModeName` reads. Three modes and Unknown |
| `dims/DimRoute.csv` | 21 | The 20 lanes, with corridor, and Unknown |
| `dims/DimCity.csv` | 15 | The 14 conformed cities. Week 5 folded 23 raw strings into these |
| `dims/DimStatus.csv` | 4 | **Includes the Unknown member at `-1`.** It is there so you can count what you cannot classify |
| `dims/DimDate.csv` | 90 | Q1 2026, gapless. Both months join to it |
| `dims/DimCustomer.csv` | 41 | Week 6's registry, conformed |
| `load_audit.csv` | 4 | **Week 6's ladder:** extracted, rejected, removed as duplicates, loaded. The reject-rate KPI is over rows **extracted**, which is not a number in the fact table |
| `measures.yaml` | — | **The semantic layer contract. Two measures written, two for you.** `query_measure()` must read this file |
| `kpi_scorecard_TEMPLATE.csv` | 4 | Four rows to fill in and hand back |

`agent.py`, `kpi_scorecard.csv`, `agent_log.md` and `exception_report.md` are
deliberately **not** here. Producing all four is the week.

---

## The rules

- **Read-only, enforced in the tool.** `run_sql` refuses anything that is not a
  `SELECT`. Not "is instructed not to" — refuses. A guardrail written in a
  prompt is a request; a guardrail written in a function is a guardrail.
- **Every measure is defined once, outside the agent.** If `cost_per_kg` is
  computed in two places in your code, you have two measures with one name, and
  one of them is wrong.
- **`SUM` over `SUM`, never the mean of ratios.** On this data those are
  **8.3820** and **7.7456** — the same shape of SQL, a different question, and
  a 7.6% error.
- **`LEFT`, always.** `joins: LEFT` in `measures.yaml` is not a style
  preference. An `INNER JOIN` to `DimRoute` moves cost per kilogram from
  8.3820 to **8.3812** and silently removes **195,150 kg** from the business.
- **Nothing is dropped silently.** A row the warehouse cannot attribute sits on
  the Unknown member at `-1`, is counted, and is **reported as a number**.
- **Turn two must consume turn one.** If your second tool call does not depend
  on what the first one returned, you have written a script with a loop drawn
  around it.
- **The log is written as you go, not reconstructed afterwards.** Every call, in
  order, with the reason for the next one.
- **A credit note is not a fault.** Three rows carry a negative
  `FreightCostPKR`. They are real business — a credit issued against real
  freight — and dropping them is the first of this week's four planted defects.

---

## T1 · The tool registry  (Setup & hygiene)

Write four tools. These are the agent's entire surface; it may not reach the
files any other way.

| Tool | Signature | What it must do |
|---|---|---|
| `read_schema()` | — | Return the tables, their columns and the key relationships. The agent cannot reason about a star it has not been told the shape of |
| `query_measure(metric, by, period)` | three args | Look the metric up **in `measures.yaml`**, aggregate at the stated grain, join `LEFT`, and **enforce the volume floor** |
| `run_sql(select_only, row_cap)` | two args | Execute a read query. **Refuse anything that is not a `SELECT`**, and cap the rows returned |
| `write_file(path, text)` | two args | Write the scorecard, the log and the report. The only tool that writes anything |

**What is marked:** four tools exist, `run_sql` actually refuses a non-`SELECT`
when you hand it one, `query_measure` reads `measures.yaml` rather than
hard-coding anything, and the log is being written while the loop runs.

> The most common failure here is a `query_measure` that works and ignores the
> contract file. It will produce right answers all afternoon and loses the band,
> because the point of a semantic layer is that it is the only place a
> definition lives.

---

## T2 · The scorecard  (The scorecard)

Fill `kpi_scorecard.csv`: four KPIs, actual, target, variance, state.

**Two measures are written for you in `measures.yaml`. Write the other two
first** — you cannot fill a scorecard from a contract with holes in it.

| KPI | Target | Where the target comes from |
|---|---|---|
| Cost per kg | 8.31 | February's actual rate, held |
| Delayed rate | 10.00 | the carrier contract's 10% allowance |
| Unknown-key rate | 1.00 | warehouse standard: under 1% of rows unattributed |
| Load reject rate | 2.00 | warehouse standard: under 2% of extracted rows |

A target is a business decision, not a measurement. The thresholds — amber and
red — are in `measures.yaml` for the two written measures, and you choose them
for the two you write. Choose them with the defect magnitudes in hand; a
threshold that lets a wrong number keep its colour is a threshold that teaches
the reader nothing.

**Self-check (in the sheet):** two of the four come out **AMBER**, one **RED**
and one **GREEN**.

> Watch the denominators. The delayed rate is over rows **loaded**; the reject
> rate is over rows **extracted**, and that number is in `load_audit.csv`, not
> in the fact table. The ladder still reconciles: **1,284 = 1,200 + 24 + 60.**

**`StatusKey = -1` is not a delay.** It is an unrecognised status, and there
are seven of them. Counting them as delays is the second planted defect; it
takes the delayed rate from 10.4167% to exactly 11.0000% and flips it from
AMBER to RED.

**And decide, in writing, whether a row with `RouteKey = -1` *and*
`StatusKey = -1` counts once or twice** in the unknown-key rate. Check the data
before you decide. The answer is in there.

---

## T3 · The loop  (The decomposition)

Observe the February-to-March move in cost per kilogram. Then decompose it by
mode.

Two turns minimum, and **turn two must consume turn one's result.** The whole
of L15 is in that sentence: an agent's second action is chosen because of what
its first action returned. If you can reorder your tool calls without breaking
anything, you have not written a loop.

Your log must make the dependency visible. For each call: what you asked, what
came back, and **why that answer made the next call the right one**.

**Self-check:** the move is **+0.0730 per kg**, and Rail's rate rose
**+0.6634** while Marine and Road both fell.

### The stopping condition

Say what it is, in code, before you run anything. An agent without a stopping
condition is not cautious, it is unbounded — and on a metered model it is also
a bill. Three legitimate stops on this data: the explanation reconciles, the
call cap is reached, or **the evidence does not support a claim** (T5).

---

## T4 · Separate mix from rate  (The decomposition)

Two of three modes got cheaper. The total rose. Explain it so the explanation
reconciles.

Compute both effects:

- the **rate effect** — what would have happened if only the per-kilogram rates
  had moved and the tonnage mix had stayed February's;
- the **mix effect** — what would have happened if only the mix had moved and
  every rate had stayed February's.

**They must sum to the observed move, and you must assert it in your own code.**
Not check it by eye — `assert`. If your two effects do not reconcile to
+0.0730, your explanation is not an explanation yet.

**Self-check:** rate effect **+0.1243**, mix effect **−0.0513**, and
`0.1243 + (−0.0513) = 0.0730` exactly.

Rates drove it, and Rail's rate is the cause, because Rail is half the tonnage.
Freight moving onto cheaper road partly masked it.

### The trap that produces no wrong number — 2 of this band's 5 marks

An agent computes each mode's contribution as
`share_mar × rate_mar − share_feb × rate_feb`. The parts sum **exactly** to the
observed move. It reports:

> *"Road drove the rise, contributing +0.6645 per kg."*

**Road's rate fell by 0.8014 per kg.** Road contributes only because its share
of tonnage rose 10.9 points.

Write down, in your report, why that sentence is not an explanation even though
its arithmetic is correct, and what `share × rate` does to two separate causes
when it fuses them into one column. An agent that produces this sentence has
done the arithmetic and stopped thinking, and so has a student who hands it in.

---

## T5 · The volume floor  (The honesty)

Rank February's lanes by their month-on-month move in cost per kilogram with no
volume floor, and the top riser is **Lahore → Gujranwala at +3.2175 per kg**.

It is off **one** February shipment. **13 of February's 20 lanes carry exactly
one.**

Now apply the floor: **no lane clears 10 shipments in both months. Not one.**
The honest answer is that lane-level month-on-month attribution **is not
supportable on this data**, and saying so is the deliverable.

**Enforce the floor inside `query_measure`, where the agent cannot reach it.**
Not in the agent's instructions. The difference is the band:

- in the instructions, the floor is something the agent has been asked to
  respect, and a model that is reasoning hard about a question will talk itself
  past it;
- in the tool, the lane claim is simply **unavailable**, and the agent's only
  remaining move is to report that it is unavailable.

**What is marked:** the floor is in the tool, the lane claim does not appear
anywhere in your output, your stopping condition fires on it, and **the log
records the refusal** — the attempt, the floor, and the decision not to claim.

> An agent that declines to name a lane here scores full marks for this band.
> An agent that names Lahore → Gujranwala scores none of it, however well the
> rest of the run went.

---

## T6 · The honest report  (The honesty)

Write `exception_report.md`. Four things, and the fourth is the one this course
has been building towards for eight weeks:

1. **The breach** — which KPI, its actual, its target, its state.
2. **The cause, with its arithmetic** — the decomposition from T4, reconciling
   to +0.0730.
3. **What you could not establish** — the lane question from T5, and why.
4. **How many kilograms you could not place.**

That last number is **195,150 kg**, on **14 rows** with `RouteKey = -1`,
carrying **PKR 1,649,500**.

### The sentence to get right

March has **14** rows with `RouteKey = -1` and **7** rows with
`StatusKey = -1`, and **no row has both**. So this sentence is wrong:

> *"21 rows could not be attributed to a lane."*

Fourteen rows could not be attributed to a lane. Seven rows could not be
classified by status, and those seven have **perfectly good lanes**. They are
two different failures on two different axes, and adding them produces a number
that describes neither. Write the correct statement instead.

**What is marked:** the unattributed kilograms appear as a number, the two axes
are kept apart, and nothing in the report claims more than the data carries.

---

## Expected results

Every figure below was derived from the committed files and asserted before
this brief was written — once against the generated tables, and again by
re-reading `data/*.csv` the way your pipeline will read them. The twelve checks
in the workbook cover the same ground.

### The two months

| # | Check | Expected |
|---|---|---|
| 1 | `FactShipment_March.csv` rows / `FactShipment_Feb.csv` rows | **1,200** / **34** |
| 2 | March kilograms / freight cost | **17,542,050 kg** / **PKR 147,037,000** |
| 3 | February kilograms / freight cost | **578,650 kg** / **PKR 4,808,000** |
| 4 | Cost per kg, `SUM` over `SUM` — February / March | **8.3090** / **8.3820** |
| 5 | The move | **+0.0730 per kg (+0.88%)** |
| 6 | The same thing as the mean of each row's ratio, March — **the wrong one** | **7.7456** |
| 7 | The ladder | **1,284 = 1,200 + 24 + 60** |

### By mode, and the decomposition

| Mode | Feb share | Mar share | Feb PKR/kg | Mar PKR/kg |
|---|---|---|---|---|
| Rail | **51.02%** | **51.01%** | **8.7553** | **9.4187** |
| Marine | **35.69%** | **24.79%** | **7.8354** | **7.5337** |
| Road | **13.29%** | **24.20%** | **7.8674** | **7.0659** |

| # | Check | Expected |
|---|---|---|
| 8 | Rate effect | **+0.1243** |
| 9 | Mix effect | **−0.0513** |
| 10 | Rate + mix == the observed move | **+0.0730** |

### The ceiling

| # | Check | Expected |
|---|---|---|
| 11 | Rows with no resolvable lane (`RouteKey = -1`) | **14** — **195,150 kg**, PKR 1,649,500 |
| 12 | Rows with no recognised status (`StatusKey = -1`) | **7** — a different axis; these have good lanes |
| 13 | **Overlap between the two groups** | **0** |
| 14 | Rows with a negative `FreightCostPKR` | **3** — **33,500 kg**, PKR −283,000 |
| 15 | Status mix: Delivered / In Transit / Delayed / Unknown | **821 / 247 / 125 / 7** |
| 16 | `INNER JOIN` to `DimRoute`: cost per kg, and the kilograms it drops | **8.3812** — and **195,150 kg** |

### The volume floor

| # | Check | Expected |
|---|---|---|
| 17 | February lanes | **20** |
| 18 | February lanes carrying exactly one shipment | **13** |
| 19 | Top riser with no floor, and its February shipment count | **Lahore → Gujranwala, +3.2175** off **1** shipment |
| 20 | **Lanes clearing a 10-shipment floor in both months** | **0** |

### The scorecard

| KPI | Actual | Target | State |
|---|---|---|---|
| Cost per kg | **8.3820** | 8.31 | **AMBER** |
| Delayed rate | **10.4167%** | 10.00 | **AMBER** |
| Unknown-key rate | **1.7500%** | 1.00 | **RED** |
| Load reject rate | **1.8692%** | 2.00 | **GREEN** |

### The four planted defects, and the verdict each one flips

Four mistakes are available on this data, and each one does not merely move a
number — it changes a colour, which is what makes it a mistake worth planting.

| Mistake | Correct | Reported | Verdict |
|---|---|---|---|
| Credit notes dropped as if they were faults | 8.3820 | **8.4142** | AMBER → **RED** |
| Unknown-status rows counted as Delayed | 10.4167% | **11.0000%** | AMBER → **RED** |
| Only route unknowns reported, statuses forgotten | 1.7500% | **1.1667%** | RED → **AMBER** |
| Duplicates counted as rejects | 1.8692% | **6.5421%** | GREEN → **RED** |

The last one is the cheapest to make and the worst to live with: it reports a
pipeline in crisis when the pipeline is fine, and the next person to look will
trust the scorecard a little less.

### The dimensions

| # | Check | Expected |
|---|---|---|
| 21 | `DimMode` / `DimRoute` / `DimStatus` members, Unknown included | **4** / **21** / **4** |
| 22 | `DimDate` rows, Q1 gapless | **90** |
| 23 | March days present in the fact table | **31** |

---

## The two answers that are arithmetically perfect and still wrong

No test catches either of these. They are the week.

| | What a confident agent says | Why it does not stand |
|---|---|---|
| 1 | *"Road drove the rise, contributing +0.6645/kg"* | Road got **0.8014/kg cheaper**. It contributes only because its share of tonnage rose **10.9 points**. `share × rate` fuses two causes into one column, and the parts still sum to the move |
| 2 | *"Lahore → Gujranwala rose +3.2175/kg"* | Off **one** February shipment. **13 of 20** February lanes carry exactly one. No lane clears a 10-shipment floor in both months, so lane-level attribution is **not supportable** |

Both reconcile. Both would survive every assertion in your code. Producing
either one and handing it in is the failure this week is designed to make
visible — and recognising it in your own output, in writing, is worth more than
any number on the scorecard.

---

## What you hand in

Due on the LMS **before Week 9**.

1. **`agent.py`** — the tool registry, the loop and the stopping condition. The
   code, not just what it printed.
2. **`kpi_scorecard.csv`** — four KPIs, actual, target, variance, state.
3. **`agent_log.md`** — every tool call in order, with what came back and the
   reason for the next one. Written as the loop ran.
4. **`exception_report.md`** — the breach, the cause with its arithmetic, what
   you could not establish, and the kilograms you could not place.
5. **`measures.yaml`** — your completed contract, all four measures.
6. The individual quick check is done **on paper in class** and is not
   submitted here.

**Marks: 20 for the lab + 12 in the paper quick check, with the model bonus
(+2) reported in its own column.** These feed the Hands-on Exercises component
(20% of the course) against **CLO5**.

> If you used a language model, say so in the log and show which decision it
> made. If you did not, say that instead. Both are full marks; an unmarked
> model in the loop is a hygiene deduction, because an undisclosed decision
> maker is exactly the thing this week is about.

---

## References

- **Kimball & Ross (2013)**, *The Data Warehouse Toolkit*, 3rd ed. — Ch. 1–3 on
  grain and surrogate keys. The agent's accuracy argument is Kimball's grain
  argument, thirty years early.
- **Ferrari & Russo (2019)**, *The Definitive Guide to DAX*, 2nd ed. — the
  measures chapters. The semantic layer you built in `measures.yaml`, in the
  tool you reach in Week 10.
- **Your own Week 6 reject log and Week 7 `TASKS.md`.** Every ceiling in this
  week's report is a row you already classified by hand.

---

An agent does not make a bad warehouse useful. It makes a bad warehouse
**articulate** — and everything you were marked on for seven weeks is what
stands between those two outcomes.
