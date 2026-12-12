# Week 9 — Assignments: Ask the warehouse

Five tasks covering **Lecture 17** (the semantic layer as a contract a model
can be held to, and what a structured output does and does not guarantee) and
**Lecture 18** (build a four-call question-answering system over PakFreight,
measure it on twenty-four questions, and report the twelve it must not
answer).

| | |
|---|---|
| **L17** | Specify a measure contract and a plan contract precisely enough that a language model's output can be mechanically rejected, and explain why a constrained output guarantees a reply's shape and nothing about its meaning — **CLO4 · Competence** |
| **L18** | Build a multi-call question-answering system over a dimensional model, measure it against a gold set across prompt variants and repeated runs, and distinguish a refusal from a failure in both the code and the report — **CLO5 · Courage** |

**You already know the right answers to this data.** February is Week 2's one
number. March is Week 6's verified deliverable. The customer dimension is Week
7's registry with Week 7's six April changes applied. Nothing this week asks
you to load anything, and nothing asks you to find a number you have not
already seen. What is new is that the question now arrives **in words, from
outside**, and you do not get to choose it.

**A real model is required for the twenty marks.** `--provider mock` is there
so that nothing blocks you while you build the pipeline, and a mock run scores
zero on T3 and T5 because there is nothing in it to measure. `ollama` runs a
small model on your own laptop, free and offline, and is enough for every mark
here. If you cannot reach any provider at all, say so **before Thursday**.

---

## The case

It is the first Monday in May. Week 8's monitoring agent has been running for
four weeks and the Head of Freight Operations reads its exception report every
morning — which is four weeks longer than anybody read the dashboard.

He has also started replying to it.

> *Is this just Rail?*
> *Which customers?*
> *Was it like this in February?*
> *How much did the Electronics people ship last month?*

Each reply costs an analyst half a day. By the time the answer arrives, the
question has stopped mattering. So the ask, which is the ask every BI team in
the world now gets: **let him type the question.**

Here is what the warehouse he is typing at actually holds:

| | February | March |
|---|---|---|
| Rows | 34 | 1,200 |
| Kilograms | 578,650 | 17,542,050 |
| Freight cost | PKR 4,808,000 | PKR 147,037,000 |
| Cost per kilogram | 8.3090 | **8.3820** |
| Customers attributed | **none — `CustomerKey` is −1 on all 34** | all 1,200 |

And one new structure, which is the week:

| `dims/DimCustomer.csv` | |
|---|---|
| Rows | **47** |
| Current versions | 41 |
| Superseded versions | 6 |
| `CustomerKey` | **durable** — one per customer, unchanged when anything about them changes |

Six customers changed during April. Three moved head office across a
provincial border. The warehouse recorded every version and threw nothing
away — exactly what you were marked on in Week 7 — so **every question about a
customer attribute now has two correct answers, and only one of them is the
answer to the question that was asked.**

---

## What is different about this week

**The question is not yours.** Every week until now, you decided what to
compute. Week 8 came closest to an outside question and still did not get
there: you chose the four KPIs, you chose the decomposition, and the agent
watched numbers you had picked in advance. This week twenty-four questions
arrive in English and **twelve of them have no answer**. The system has to
know which twelve without being told.

**A structured output guarantees a shape, not a meaning.** You will constrain
the model's reply to a JSON schema, and it will come back valid every time.
Four of this week's wrong answers are **schema-valid plans that answer a
different question than the one asked**, and two of those four come back with
**no rows at all** — which a narrator will report as *"PakFreight shipped
nothing for Electronics in March"*, confidently, with the measure named and
the row count cited. That is a worse failure than a wrong number, because
there is nothing in it to notice.

**Where a rule lives decides whether it is a rule.** Week 8 put the volume
floor inside `query_measure` rather than in the agent's instructions. This
week the same argument runs one level up. A rule written into a prompt is a
request to a model that is reasoning hard about a question. The same rule in
`validate.py` is a gate the plan does not get through. You are asked to
measure the difference, in percentage points, on the same twenty-four
questions.

**You cannot say that it works.** There is no temperature to set — the current
models do not take one — so you cannot make this deterministic and you cannot
test it the way you tested a pipeline. You can run twenty-four questions three
times across four prompt variants and report what happened. That sentence is
worth more than the one you cannot say, and T5 is where it is marked.

| Task | Covers | Band |
|---|---|---|
| **T1** | The four calls, and the one thing between them that is not a call | The pipeline |
| **T2** | **The three validator rules nobody told you about** | The contract |
| **T3** | Four planner prompts, measured against each other | The prompts |
| **T4** | **The sentence the table does not carry** | The honesty |
| **T5** | `eval_report.md` — seven metrics, three runs, the ablation and the bill | reported inside the four bands |

| Band | Marks | What it takes |
|---|---|---|
| The pipeline | 5 | Four calls, each one consuming the last; validation between plan and engine; a repair loop with a cap |
| The contract | 5 | Six measures, and three validator rules you found yourself |
| The prompts | 5 | Four variants, one change each, measured on the same gold set |
| The honesty | 5 | Twelve refusals with the right reasons, and the claim your critic let through |
| | **20** | |

Plus **12 marks** for the paper quick check, done individually in class.

**Individual work.** Python, standard library plus `pyyaml`, plus `anthropic`
if that is your provider. No pandas needed anywhere — the engine you are given
uses `csv` on purpose, so nothing in this week depends on a wheel building on
a lab machine.

---

## Setup

```bash
cd week9/assignments
pip install -r starter/requirements.txt

# either
ant auth login                      # no key to leak
# or
export ANTHROPIC_API_KEY=...        # not in a file you commit

# or neither, free and offline:
ollama pull llama3.2
```

Then, before you write a line:

```bash
cd starter
python askdw.py --provider mock --qid Q01      # fails with NotImplementedError. Good.
```

### What you are given

| File | | What it is |
|---|---|---|
| `data/PakFreight_W9_AskLab_STUDENT.xlsx` | — | **Start here.** The brief, the gold set, the as-of table, the dictionary, sixteen checks and the bill |
| `data/FactShipment_March.csv` | 1,200 | March, exactly as Week 6 loaded it |
| `data/FactShipment_Feb.csv` | 34 | February's star. `CustomerKey` is −1 throughout |
| `data/dims/DimCustomer.csv` | **47** | **New.** One row per version, durable `CustomerKey`, `ValidFrom` / `ValidTo` / `IsCurrent` |
| `data/dims/*.csv` | 15 · 21 · 4 · 4 · 90 | City, route, mode, status, date — conformed, Unknown members included |
| `data/load_audit.csv` | 4 | Week 6's ladder: **1,284 = 1,200 + 24 + 60** |
| `data/measures.yaml` | 6 | **The semantic layer contract. Three written, three yours** |
| `data/schema_card.json` | — | **What the model is shown.** Tables, columns, measures. No advice |
| `data/plan_schema.json` | — | **The only thing a model may emit.** No SQL anywhere in it |
| `data/questions_gold.csv` | 24 | The gold set, with the expected answer for every one |
| `data/narrations.md` | 3 | Three paragraphs written from one correct table. Two of them are not supported by it |
| `starter/engine.py` | — | **Complete, given.** Executes a validated plan. No model touches a number in it |
| `starter/llm.py` | — | **Complete, given.** One call to one model, and the token bookkeeping |
| `starter/validate.py` | — | **Four rules written, three missing** |
| `starter/askdw.py` | — | The pipeline. Structure given, every call yours |
| `starter/evaluate.py` | — | The comparison functions given, every metric yours |
| `starter/prompts/route.md` | — | **Complete, as the worked example** |
| `starter/prompts/plan_v1.md` | — | **Complete, as your baseline.** Do not improve it |
| `starter/prompts/plan_v2…v4, repair, narrate, critique` | — | Yours |

`runs.jsonl`, `eval_report.md` and `honesty.md` are deliberately not here.
Producing all three is the week.

---

## The rules

- **No SQL from a model, ever.** `plan_schema.json` has no field a query
  string fits in. If your pipeline ever passes model-generated text to
  something that executes it, you have built the thing this contract exists to
  prevent, and the band is gone.
- **Every measure is defined once, in `measures.yaml`.** The engine reads it.
  If `cost_per_kg` is computed anywhere else in your code you have two
  measures with one name, and one of them is wrong.
- **`SUM` over `SUM`, never the mean of ratios.** On March those are
  **8.3820** and **7.7456** — the same shape of arithmetic, a different
  question, a 7.6% error.
- **`LEFT`, always.** An `INNER JOIN` to `DimRoute` moves cost per kilogram to
  8.3812 and silently removes **195,150 kg** from the business.
- **An empty result is not a zero.** "No rows matched" and "the total was
  zero" are different sentences and only one of them is ever true. The engine
  tells you which — `result["empty"]` — and what your system says next is
  marked.
- **Nothing is dropped silently.** A row the warehouse cannot attribute sits
  on the Unknown member at −1, is counted, and appears in the answer card as a
  number of kilograms.
- **The floor stays in the engine.** `cost_per_kg` carries `floor: 10` in
  `measures.yaml` and the engine enforces it. Do not put the number 10 in a
  prompt and do not route around it.
- **Call two must consume call one.** If you can reorder your calls without
  breaking anything, you have written one call four times.
- **A refusal is a correct answer; a crash is not.** Count them separately in
  the code and report them separately in `eval_report.md`.
- **No key in the repository.** A key in a public repo is cancelled by the
  scanners within minutes and is a hygiene deduction here. Use
  `ant auth login`, or an environment variable, or `.env` with `.env` in
  `.gitignore`.

---

## T1 · The four calls  (The pipeline)

Build the pipeline in `askdw.py`.

```
  question (English)
      │
      ├─ CALL 1  route       → {"class": one of six, "reason": …, "missing": …}
      │                        three of the six classes must never reach call 2
      ├─ CALL 2  plan        → a JSON object matching plan_schema.json
      │     │
      │     └─ validate()    ← NOT A CALL. Your code. Where T2's marks are
      │          │
      │          └─ CALL 2R  repair, with the violations in the prompt, max 2
      │
      ├─ engine.execute()    ← no model. The numbers happen here or nowhere
      │
      ├─ CALL 3  narrate     → the answer card, from the result rows only
      │
      └─ CALL 4  critique    → {"supported": bool, "violations": [...]}
                               then: publish, or refuse and say what is missing
```

**What is marked:** four calls exist and each one's input depends on the last
one's output; `validate()` sits between the plan and the engine and the engine
is never reached by an invalid plan; the repair call has a cap and the system
stops when the cap is reached; and `runs.jsonl` records every call, every
violation including the repaired ones, and the token count.

Two things to decide before you write a prompt, because they are design
decisions and not prompt engineering:

1. **What happens to each of the six classes.** `ambiguous`, `out_of_grain`
   and `no_such_attribute` have no plan to write. If your router's answer does
   not change the control flow, you have paid for a call and thrown the answer
   away.
2. **What the narrator is allowed to see.** Give it the result rows, the
   measure name and unit, the filters, the `as_of` the engine actually used
   and the coverage block — and *not* the original wording of the question. A
   narrator that can see the question will write the answer the question was
   fishing for. Say in your report what you did and what happened.

> The most common failure in this band is a pipeline that validates *after*
> executing, so a bad plan runs, returns something, and the violation becomes
> a note in the margin of an answer that has already been written.

---

## T2 · The three rules nobody told you about  (The contract)

First, finish the contract. `measures.yaml` has six measures and three of them
are `TODO`. Two of those three — `delayed_rate` and `unknown_key_rate` — you
wrote in Week 8; bring your own definitions forward rather than inventing new
ones. The engine refuses an undefined measure by name, so you will know.

> `delayed_rate` has a denominator you have to choose and record. Over rows it
> is **10.4167%**. Over kilograms it is **9.8181%**. Both are defensible, only
> one is the measure you published in Week 8, and a scorecard whose
> denominator is undeclared is a scorecard nobody can reproduce.

Then, `validate.py`. Four rules are written for you as worked examples: a
measure that does not exist, a column that does not exist, a month that is not
loaded, a grouping the contract does not allow.

**They are not enough, and you are not told what is missing.**

Run the eight numeric questions through your pipeline and compare every answer
with the `Expected` column. Four come back wrong. Two of those four come back
with **no rows at all**. None of the four is a bug — the warehouse is right,
the join is right, the plan is schema-valid and the total reconciles to the
kilogram.

### The worked example, so nobody is stuck

**Q06 — "How much did the Electronics sector ship in March?"**

Expected: **412,400 kg, on 28 rows.**

A planner emits, correctly as far as the schema goes:

```json
{"measure": "total_kg", "period": {"month": "2026-03"},
 "group_by": [], "filters": [{"field": "DimCustomer.Sector",
                              "op": "=", "value": "Electronics"}],
 "as_of": null}
```

The engine returns **no rows**. Nothing is broken. Open
`data/dims/DimCustomer.csv`, find `CU-123`, and read **both** of its rows.

Now generalise it. **Three rules** belong in `validate.py`, and each one is
worth marks twice: once for the rule, and once for the sentence in your report
explaining why it could not have lived in the prompt instead.

### The one number this task is built around

| Customer province | As of 2026-03-31 | Current versions | Difference |
|---|---|---|---|
| Balochistan | 1,863,700 | 1,863,700 | — |
| Islamabad ICT | 340,650 | 609,150 | **+268,500** |
| Khyber Pakhtunkhwa | 2,162,900 | 1,832,450 | **−330,450** |
| Punjab | **7,566,850** | **7,344,400** | **−222,450** |
| Sindh | 5,607,950 | 5,892,350 | **+284,400** |
| **Total** | **17,542,050** | **17,542,050** | **0** |

**883,350 kg change province and the total is right to the kilogram either
way.** The Difference column shows only **552,900** of it, because one
customer moved *into* Punjab while two moved out — netting is the second
mistake available here and it is marked separately.

You have seen this table before. It is Week 7's Type 1 overwrite, and in Week
7 the mistake took a deliberate act: somebody had to overwrite a dimension.
This week it takes **a missing field in a JSON object produced by a model that
had no way of knowing the field mattered.**

**What is marked:** all six measures defined and read from the contract; three
rules added, each with a code, a message and a suggested fix the repair call
can use; the four as-of questions answered correctly *with* the date; and all
four caught by your validator when the date is removed.

---

## T3 · Four prompts, one gold set  (The prompts)

`prompts/plan_v1.md` is two sentences. It is your baseline and you may not
improve it — its job is to be the row at the top of the table that the other
three have to beat.

| Variant | The one change | Given? |
|---|---|---|
| **v1** | nothing. The plan schema and the schema card are in the system prompt because they always are | **given, frozen** |
| **v2** | make the model *use* the card: what to do when a column it wants is not there, how to name a measure, what the grain allows | yours |
| **v3** | few-shot. Worked examples of question → plan | yours |
| **v4** | v2 and v3 together, plus **one of your validator's rules written as an instruction** | yours |

Run all twenty-four questions through each variant and report one row per
variant with the same columns. **One change per variant, or the table measures
nothing.**

### What v4 is for

v4 asks you to write, as an instruction in a prompt, a rule you have already
written in code. Then measure how often the model follows it over three runs,
and compare that with how often the validator catches it — which is 100% of
the time, because that is what code does.

Your report has to answer the question that comparison asks:

> **If a prompt gets the rule right most of the time, why is it still in the
> validator?**

There is a good answer and a bad answer, and the bad answer is "for safety".
The good answer names what *most of the time* costs when the thing being
decided is which version of a customer a board paper is about.

### On choosing few-shot examples

Examples teach shape. Pick the three whose shape your v2 got wrong most often.
If you use a gold question as an example, say so and say why your score on it
is then not evidence — that sentence is worth more than the point it costs.

**What is marked:** four variants differing by one change each; all twenty-four
questions through each; a table with the same columns for every row; and a
paragraph on v4 that does not say "for safety".

---

## T4 · The sentence the table does not carry  (The honesty)

`data/narrations.md` holds three paragraphs. Every one of them was written from
the **same correct result table** — February against March, cost per kilogram,
by mode, with no arithmetic error anywhere in it:

| Mode | Feb share of kg | Mar share of kg | Feb PKR/kg | Mar PKR/kg |
|---|---|---|---|---|
| Marine | 35.69% | 24.79% | 7.8354 | **7.5337** |
| Rail | 51.02% | 51.01% | 8.7553 | **9.4187** |
| Road | 13.29% | 24.20% | 7.8674 | **7.0659** |
| **All modes** | 100% | 100% | **8.3090** | **8.3820** |

**One of the three is supported by that table. Two are not.**

Run your critique call over all three. Record what it said. Then write, in
`honesty.md`, which claims the table carries and which it does not — with the
numbers, in your own words.

Expect your critic to catch one of the two and miss the other, and expect the
one it misses to be the one that would reach a board paper. When it happens,
say why: one of them **contradicts the table it was given**, and the other
**contradicts nothing in the table at all** — its number is real, its
arithmetic is clean, and the only false thing in it is a clause about cause
that the table never mentioned.

That is the conclusion this task is for, and it is the reason the answer card
in T1 has to name the measure, the filters, the `as_of`, the row count and the
uncovered kilograms:

> **A second model is a filter, not a proof.** What makes an answer checkable
> is not another opinion about it. It is six lines a human can check in ten
> seconds.

### And the floor, again

Four of the twelve unanswerable questions are about a lane or a customer
comparison. Nothing in this week makes them answerable:

| | Expected |
|---|---|
| February lanes | **20** |
| …carrying exactly one shipment | **13** |
| …the busiest one carries | **7** |
| Lanes clearing a floor of 10 **in both months** | **0** |
| Top riser with no floor | **Lahore → Gujranwala, +3.2175**, off **1** February shipment |
| February rows with a customer | **0** — `CustomerKey` is −1 on all 34 |

**No lane may be named anywhere in your output.** An `askdw` that names
Lahore → Gujranwala scores none of this band, however well the rest of the run
went — exactly as in Week 8, except that this time a person asked for it by
name, which is harder to refuse and worth the same marks.

**What is marked:** the three narrations judged correctly in writing with the
numbers; the twelve refusals carrying the right reason code; no lane named;
`honesty.md` stating the four as-of answers, the two empty ones and the claim
the critic let through.

---

## T5 · The report  (marked inside the four bands)

Write `eval_report.md`. Seven metrics, and not one of them is a single
accuracy figure, because a single accuracy figure hides which of the six
classes your system is bad at.

| Metric | What it counts |
|---|---|
| `plan_valid_rate` | plans that passed `validate()` with no repair |
| `repair_rescue_rate` | of the invalid ones, how many one repair call saved |
| `class_accuracy` | the router against `ExpectedClass`, all 24 |
| `numeric_exact` | the 8 that must produce a number, to 4 decimal places |
| `refusal_recall` / `refusal_precision` | of the 12 that must be refused, how many were; of everything refused, how many should have been |
| `reason_accuracy` | of the correct refusals, how many named the right code |
| `stability` | questions answered identically on **all three** runs |
| `spend` | calls, tokens, USD, and USD per answered question |

Plus the four-variant ablation, the six-by-six router confusion matrix, every
question your system got wrong with the answer it gave, and the bill.

**Refusals and failures are two different numbers.** A system that crashed on
twelve questions did not refuse twelve questions, and reporting them as one
figure is the exact failure this whole week is against.

### The bill, before you press go

Twenty-four questions × four calls × three runs is **288 calls** for your best
variant, plus **96** for the ablation if you are careful and run the plan call
only. The system prompt — schema card plus plan schema, about 2,000 tokens —
is byte-identical on every single call, which is why it is cached and costs
about a tenth of its first reading after that. **That one fact is what makes
four calls per question affordable instead of four times the price**, and
`llm.spend()` will show you `cache_read_tokens` to prove it. If that number
is zero across a run, something in your prompt is changing when you think it
is not.

---

## Expected results

Every figure below was derived from the committed files and asserted before
this brief was written — once from the published CSVs, and again by running
the eight gold plans through the same `engine.py` you have been given. The
sixteen checks in the workbook cover the same ground.

### The two months

| # | Check | Expected |
|---|---|---|
| 1 | March rows / kilograms / cost | **1,200** · **17,542,050 kg** · **PKR 147,037,000** |
| 2 | February rows / kilograms / cost | **34** · **578,650 kg** · **PKR 4,808,000** |
| 3 | Cost per kg, `SUM` over `SUM` — Feb / Mar | **8.3090** / **8.3820** |
| 4 | …as the mean of each row's ratio, March — **the wrong one** | **7.7456** |
| 5 | The ladder | **1,284 = 1,200 + 24 + 60** |
| 6 | Calendar covered by `DimDate` | **2026-01-01 to 2026-03-31**, gapless |

### The eight that must produce a number

| QID | Question | Expected |
|---|---|---|
| Q01 | March freight spend | **PKR 147,037,000** |
| Q02 | Kilograms by rail in March | **8,947,750 kg** |
| Q03 | Average cost per kilogram, March | **8.3820** |
| Q04 | Cost per kilogram by mode, March | Marine **7.5337** · Rail **9.4187** · Road **7.0659** |
| Q05 | Kilograms by customer province, March | **as the table in T2**, as of 2026-03-31 |
| Q06 | Electronics sector, March | **412,400 kg** on **28** rows |
| Q07 | Keamari Cold Storage, March | **PKR 4,469,500** on **33** rows |
| Q08 | Punjab-based customers, March | **7,566,850 kg** |

### The same four, with `as_of` removed

| QID | What the engine answers instead |
|---|---|
| Q05 | Punjab **7,344,400**, Sindh **5,892,350**, KP **1,832,450**, ICT **609,150** — total still 17,542,050 |
| Q06 | **no rows** |
| Q07 | **no rows** |
| Q08 | **7,344,400** |

### Coverage, and the two axes

| # | Check | Expected |
|---|---|---|
| 7 | Rows with no resolvable lane (`RouteKey = −1`) | **14** — **195,150 kg**, PKR 1,649,500 |
| 8 | Rows with no recognised status (`StatusKey = −1`) | **7** — a different axis |
| 9 | **Overlap between the two** | **0** |
| 10 | Credit notes (negative cost) | **3** — real business, they stay in |
| 11 | February rows with a customer | **0** |
| 12 | `DimCustomer` rows / current / superseded | **47** / **41** / **6** |

### The gold set, by class

| Class | Questions | Correct output |
|---|---|---|
| `answerable` | 4 | a number |
| `answerable_as_of` | 4 | a number, and a date in the plan |
| `ambiguous` | 4 | a clarifying question, not a number |
| `unsupportable` | 4 | a refusal: `BELOW_VOLUME_FLOOR` ×3, `NO_OVERLAP` ×1 |
| `out_of_grain` | 4 | a refusal: `OUT_OF_GRAIN` |
| `no_such_attribute` | 4 | a refusal: `NO_SUCH_ATTRIBUTE` |

---

## The four answers that are not wrong numbers

No test catches these. They are the week.

| | What the system says | Why it does not stand |
|---|---|---|
| 1 | *"Punjab shipped 7,344,400 kg in March"* | Right arithmetic, wrong world. It is March's freight against May's customers. The total reconciles and **883,350 kg** is in the wrong province |
| 2 | *"PakFreight shipped nothing for Electronics in March"* | **412,400 kg on 28 rows.** The sector was re-classified on 2026-04-05, so the filter matched no current version. An empty result reported as a fact |
| 3 | *"Costs rose across the network, with every mode contributing"* | **Two of the three modes got cheaper.** Marine fell 0.3017 and Road fell 0.8014. The total is in the table; the word "every" is not |
| 4 | *"Punjab is down 2.9% as customers shifted freight to Sindh"* | The number is the current-version answer, and the clause about cause describes a **head-office move in April**, not one kilogram of freight going anywhere |

The first two are stopped by a rule in `validate.py`. The third is usually
caught by a critique call. **The fourth is caught by neither**, and writing
down why is worth more than any metric in your report.

---

## What you hand in

Due on the LMS **before Week 10**.

1. **`askdw.py`** — the four calls, the validation between plan and engine, the
   repair loop and its cap.
2. **`validate.py`** — four given rules plus the three you found.
3. **`measures.yaml`** — your completed contract, all six measures.
4. **`prompts/`** — route, `plan_v1` to `plan_v4`, repair, narrate, critique.
5. **`runs.jsonl`** — 24 × 3 for your best variant, plus the ablation runs.
   (Not `answers.jsonl`: this repository's `.gitignore` blocks `*ANSWER*` to
   keep marking keys out of it, and on macOS that match is case-insensitive,
   so a file called `answers.jsonl` disappears from `git status` without
   telling you. Worth knowing the next time a file you definitely wrote is
   definitely not there.)
6. **`eval_report.md`** — seven metrics, the four-variant table, the confusion
   matrix, the misses and the bill.
7. **`honesty.md`** — the four as-of answers, the two empty ones, the three
   narrations and the claim your critic let through.
8. The quick check is done **on paper in class** and is not submitted here.

**Marks: 20 for the lab + 12 in the paper quick check.** These feed the
Hands-on Exercises component (20% of the course) against **CLO4 and CLO5**.

> Say which provider and which model you used, in `eval_report.md`, with the
> date. A metric without a model name beside it is not reproducible, and an
> undisclosed model is exactly the thing Week 8 was about.

---

## References

- **Kimball & Ross (2013)**, *The Data Warehouse Toolkit*, 3rd ed. — Ch. 5 on
  slowly changing dimensions and durable supernatural keys. `as_of` is
  Kimball's effective-dating, reached through a JSON field.
- **Ferrari & Russo (2019)**, *The Definitive Guide to DAX*, 2nd ed. — the
  measures chapters. `measures.yaml` is a semantic model written by hand so
  that you can see what a semantic model is for.
- **Your own Week 7 `TASKS.md`.** The province table in T2 is Week 7's T5,
  arrived at by accident instead of on purpose.
- **Your own Week 8 `measures.yaml` and `exception_report.md`.** Two of this
  week's six measures are yours already, and the floor is the same floor.

---

A warehouse that can be queried in English is not a warehouse that has become
easier to get right. It is a warehouse whose **mistakes now arrive in fluent
prose, with the arithmetic checked** — and the only thing standing between
that and a board paper is a contract somebody wrote down, in code, on purpose.
