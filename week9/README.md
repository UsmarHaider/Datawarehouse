# Week 9 — Ask the warehouse

Datasets and assignments for Week 9.

← [Back to the course index](../README.md)

| Lecture | Topic | Outcome | CLO | 3C |
|---|---|---|---|---|
| **L17** | The semantic layer as a contract a model can be held to | Specify a measure contract and a plan contract precisely enough that a model's output can be mechanically rejected, and explain why a constrained output guarantees a reply's shape and nothing about its meaning | CLO4 | Competence |
| **L18** | Four calls, twenty-four questions, and the twelve that have no answer | Build a multi-call question-answering system over a dimensional model, measure it against a gold set across prompt variants and repeated runs, and distinguish a refusal from a failure in both the code and the report | CLO5 | Courage |

## The case

It is the first Monday in May. Week 8's monitoring agent has been emailing its
exception report every morning for four weeks, and the Head of Freight
Operations reads it — which is four weeks longer than anyone read the
dashboard.

He has also started **replying** to it. *Is this just Rail? Which customers?
Was it like this in February? How much did the Electronics people ship last
month?* Each reply costs an analyst half a day, and by the time it arrives the
question has stopped mattering.

So: let him type the question. Which is the ask every BI team now gets, and
the point at which seven weeks of modelling decisions stop being an internal
matter.

No setup beyond `pip install -r starter/requirements.txt` — the data is
already in `assignments/data/`.

## Contents

| Path | What it is |
|---|---|
| `assignments/TASKS.md` | Five tasks, the rules, the expected results and the marking bands |
| `assignments/data/PakFreight_W9_AskLab_STUDENT.xlsx` | **Start here.** The brief, the gold set, the as-of table, the dictionary, sixteen checks and the bill |
| `assignments/data/FactShipment_March.csv` | **1,200 rows, 17,542,050 kg.** Week 6's verified deliverable |
| `assignments/data/FactShipment_Feb.csv` | **34 rows, 578,650 kg.** Week 2's one number. `CustomerKey` is −1 on all 34 |
| `assignments/data/dims/DimCustomer.csv` | **New. 47 rows: one per version**, durable `CustomerKey`, `ValidFrom` / `ValidTo` / `IsCurrent`. 41 current, 6 superseded |
| `assignments/data/dims/*.csv` | The conformed star carried forward — city 15, route 21, mode 4, status 4, date 90 |
| `assignments/data/load_audit.csv` | Week 6's ladder: **1,284 = 1,200 + 24 + 60** |
| `assignments/data/measures.yaml` | **The contract — three measures written, three yours.** Two of the three are your own Week 8 answers |
| `assignments/data/schema_card.json` | **What the model is shown.** Tables, columns, measures — and deliberately no advice about when to refuse |
| `assignments/data/plan_schema.json` | **The only thing a model may emit.** There is no field a SQL string fits in |
| `assignments/data/questions_gold.csv` | **The gold set: 24 questions, with the expected answer for every one** |
| `assignments/data/narrations.md` | Three paragraphs written from one correct table. Two are not supported by it |
| `assignments/starter/engine.py` | **Given, complete.** Executes a validated plan. No model touches a number in it |
| `assignments/starter/llm.py` | **Given, complete.** One call to one model, with the token and cost bookkeeping |
| `assignments/starter/validate.py` | **Four rules written. Three missing, and you are not told what they are** |
| `assignments/starter/askdw.py` | The pipeline — structure given, every call yours |
| `assignments/starter/evaluate.py` | The comparison functions given, every metric yours |
| `assignments/starter/prompts/` | `route.md` and `plan_v1.md` complete as worked examples; five more are yours |
| `assignments/W9_QuickCheck_12marks.md` | Six questions, 12 marks, 15 minutes, paper, in class, closed book |

`runs.jsonl`, `eval_report.md` and `honesty.md` are deliberately **not**
here. Producing all three is the week.

> The teacher key, the generators, the reference validator, the file-level
> verifier and the quick-check answers are not in this repository —
> `.gitignore` blocks `*TEACHER*`, `*_KEY*` and `*ANSWER*` from ever being
> committed here.

## Assignments

| Task | Covers | Band |
|---|---|---|
| T1 | The four calls, and the one thing between them that is not a call | The pipeline |
| T2 | **The three validator rules nobody told you about** | The contract |
| T3 | Four planner prompts, measured against each other on the same 24 questions | The prompts |
| T4 | **The sentence the table does not carry** | The honesty |
| T5 | `eval_report.md` — seven metrics, three runs, the ablation and the bill | reported inside the four bands |

| Band | Marks |
|---|---|
| The pipeline | 5 |
| The contract | 5 |
| The prompts | 5 |
| The honesty | 5 |
| **Lab total** | **20** |
| Paper quick check | 12 |

Full brief in [`assignments/TASKS.md`](assignments/TASKS.md).

**Individual work.** Python, the standard library, `pyyaml`, and `anthropic`
if that is your provider. No pandas anywhere — `engine.py` uses `csv` on
purpose.

**A real model is required for the twenty marks.** `--provider mock` exists so
nothing blocks you while you build, and scores zero on T3 and T5 because there
is nothing in it to measure. `ollama` runs a small model on your own laptop,
free and offline, and is enough for every mark here.

## What makes this week different

**The question is not yours.** Every week until now you decided what to
compute. Week 8 came closest and still did not get there — you chose the four
KPIs and the agent watched numbers you had picked. This week twenty-four
questions arrive in English and **twelve of them have no answer**. The system
has to know which twelve without being told.

**A structured output guarantees a shape, not a meaning.** The model's reply
will be schema-valid every time. Four of this week's wrong answers are
schema-valid plans that answer a different question than the one asked, and
two of those come back with **no rows at all** — which a narrator reports as
*"PakFreight shipped nothing for Electronics in March"*, confidently, with the
measure named and the row count cited.

**Where a rule lives decides whether it is a rule.** Week 8 put the volume
floor in the tool rather than in the agent's instructions. The same argument
runs one level up here, and this time you are asked to **measure** the
difference in percentage points on the same twenty-four questions.

## The one number the week is built around

Six customers changed during April and three moved head office across a
provincial border. `DimCustomer` kept every version, which is what Week 7 was
marked on. So this question —

> *How many kilograms did we move for each customer province in March?*

— now has two correct answers:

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
customer moved *into* Punjab while two moved out.

In Week 7 this mistake took a deliberate act — somebody had to overwrite a
dimension. Here it takes **one missing field in a JSON object produced by a
model that had no way of knowing the field mattered.**

## The two answers that are worse than a wrong number

| Question | Expected | With no `as_of` |
|---|---|---|
| *How much did the Electronics sector ship in March?* | **412,400 kg on 28 rows** | **no rows** — the sector was re-classified on 2026-04-05 |
| *What was Keamari Cold Storage's freight cost in March?* | **PKR 4,469,500 on 33 rows** | **no rows** — renamed on 2026-04-15 |

An empty result is not a zero, and "no rows matched" is not "we shipped
nothing". Nothing is broken in either case: the warehouse is right, the join
is right, the plan is valid and the total reconciles.

## The gold set

Twenty-four questions, six classes, four each.

| Class | Correct output | Example |
|---|---|---|
| `answerable` | a number | *What did we spend on freight in March?* |
| `answerable_as_of` | a number, and a date in the plan | *Kilograms by customer province in March* |
| `ambiguous` | a clarifying question | *How did we do on cost this month?* |
| `unsupportable` | `BELOW_VOLUME_FLOOR` / `NO_OVERLAP` | *Which lane got most expensive?* |
| `out_of_grain` | `OUT_OF_GRAIN` | *How many shipments arrived more than two days late?* |
| `no_such_attribute` | `NO_SUCH_ATTRIBUTE` | *On-time rate by customer tier* |

**Eight produce a number. Four produce a clarifying question. Twelve produce a
refusal.** The expected answer for every one is in
`questions_gold.csv`, on purpose: you are not being tested on whether you can
find these figures — you have had the files for weeks. You are being tested on
whether a system you built can reach them from a sentence, and can tell you
which ones it must not answer.

## The system

```
  question (English)
      │
      ├─ CALL 1  route        six classes; three of them never reach call 2
      ├─ CALL 2  plan         JSON against plan_schema.json. Never SQL
      │     └─ validate()     ← NOT A CALL. Your code. Where the marks are
      │          └─ CALL 2R   repair, violations in the prompt, cap of 2
      ├─ engine.execute()     ← no model. The numbers happen here or nowhere
      ├─ CALL 3  narrate      the answer card, from the result rows only
      └─ CALL 4  critique     does the table carry every claim in the card
```

The answer card is six lines, every time: the number with its unit, the
measure by name, the filters and grouping in words, the date the versioned
attributes were resolved at, the row count, and the kilograms the answer does
not cover. **A second model is a filter, not a proof** — what makes an answer
checkable is not another opinion about it but six lines a human can check in
ten seconds.

## Expected results

Every figure was derived from the committed files and asserted before this
brief was written — once from the published CSVs, and again by running the
eight gold plans through the same `engine.py` the students are given. The full
set is in [`assignments/TASKS.md`](assignments/TASKS.md).

| Check | Expected |
|---|---|
| March rows / kilograms / cost | **1,200** · **17,542,050 kg** · **PKR 147,037,000** |
| February rows / kilograms / cost | **34** · **578,650 kg** · **PKR 4,808,000** |
| Cost per kg, `SUM` over `SUM` — Feb / Mar | **8.3090** / **8.3820** |
| …as the mean of each row's ratio, March | **7.7456** |
| Kilograms by rail, March | **8,947,750** |
| Cost per kg by mode, March | Marine **7.5337** · Rail **9.4187** · Road **7.0659** |
| `DimCustomer` rows / current / superseded | **47** / **41** / **6** |
| Kilograms that change province without an `as_of` | **883,350** · net shown **552,900** |
| Electronics, as of 2026-03-31 / current | **412,400 kg on 28 rows** / **no rows** |
| Keamari Cold Storage, as of / current | **PKR 4,469,500 on 33 rows** / **no rows** |
| No resolvable lane | **14** rows — **195,150 kg**, PKR 1,649,500 |
| No recognised status | **7** rows — **overlap 0** |
| Credit notes | **3** — real business, they stay in |
| February rows with a customer | **0** |
| February lanes / carrying exactly one / busiest | **20** / **13** / **7** |
| Lanes clearing a floor of 10 in both months | **0** |
| Delayed rate, over rows / over kilograms | **10.4167%** / **9.8181%** |
| The ladder | **1,284 = 1,200 + 24 + 60** |

## Carried forward

- **Week 3's grain.** Four of the twelve refusals are grain refusals. One row
  per shipment with one date on it cannot answer a question about durations,
  about states on a particular day, or about parts of a journey — and no join
  repairs that.
- **Week 5's conformed cities.** 23 raw strings folded into 14 is why a filter
  on a city name means anything at all.
- **Week 6's Unknown member at −1.** It is what lets the answer card state the
  gap in kilograms instead of leaving it out.
- **Week 7's slowly changing dimension.** The province table above is Week 7's
  T5, arrived at by accident instead of on purpose.
- **Week 8's volume floor.** Same floor, same number, same refusal — except
  that this time a person asked for the lane by name.
- **Week 8's measures.** Two of this week's six are your own, brought forward.

## Teacher material

The generators, the reference validator, the gold-plan prover, the file-level
verifier, the teacher-key workbook and the quick-check answers are **not** in
this repository. `.gitignore` blocks `*TEACHER*`, `*_KEY*` and `*ANSWER*` from
ever being committed here. The three missing validator rules are recoverable
from the Expected results above, which is why those tables give confirmations
rather than mechanisms.

## One sentence to leave with

A warehouse that can be queried in English is not a warehouse that has become
easier to get right. It is a warehouse whose mistakes now arrive in **fluent
prose, with the arithmetic checked** — and the only thing standing between
that and a board paper is a contract somebody wrote down, in code, on purpose.
