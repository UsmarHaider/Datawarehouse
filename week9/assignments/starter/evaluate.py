"""
evaluate.py — score a run against the gold set. THIS FILE IS MOSTLY YOURS.

The comparison functions are given, so that every submission in the class
scores the same output the same way. The metrics and the report are yours.

A language model has no temperature setting any more and is not deterministic.
That is not a problem to be worked around; it is the reason this file exists.
You cannot say "my system works". You can say "on 24 questions, three runs,
this is what it did", and that sentence is worth more.

    python evaluate.py runs.jsonl --out eval_report.md
"""

import argparse
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("ASKDW_DATA", os.path.join(os.path.dirname(HERE), "data"))


# ------------------------------------------------------------------ GIVEN
def canon_number(text):
    """One way of writing a number, so 8.382 and 8.3820 and '8.3820' agree."""
    try:
        return f"{float(str(text).replace(',', '').strip()):.4f}"
    except (TypeError, ValueError):
        return None


def canon_answer(value, shape):
    """
    Canonical form of one answer, for comparison with the Expected column.

      scalar  -> '147037000' or '8.3820'
      table   -> 'label=value;label=value', sorted by label
      refusal -> 'refuse: CODE'
      clarify -> 'clarify: ...'  (compared loosely: the code, not the wording)
    """
    if value is None:
        return "none"
    if shape == "table":
        if isinstance(value, dict):
            pairs = value.items()
        else:
            pairs = [(r["label"], r["value"]) for r in value]
        return ";".join(f"{k}={canon_number(v) if '.' in str(v) else int(float(v))}"
                        for k, v in sorted(pairs))
    s = str(value).strip()
    if s.startswith(("refuse", "clarify")):
        return s.split(":")[0].strip() + ": " + s.split(":", 1)[1].strip()
    n = canon_number(s)
    if n is None:
        return s
    return n if "." in s else str(int(float(n)))


def matches(got, expected, shape):
    """Scalar and table answers must match exactly. A refusal must match its CODE."""
    g, e = canon_answer(got, shape), canon_answer(expected, shape)
    if shape in ("refusal", "clarify"):
        return g.split(":")[0] == e.split(":")[0] and (
            shape == "clarify" or g.split(":")[1].strip() == e.split(":")[1].strip())
    if shape == "scalar" and e.endswith(".0000") is False and "." not in e:
        return g.replace(".0000", "") == e
    return g == e


def load(answers_path):
    gold = {}
    with open(os.path.join(DATA, "questions_gold.csv"), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            gold[row["QID"]] = row
    runs = []
    with open(answers_path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                runs.append(json.loads(line))
    return gold, runs


# ------------------------------------------------------------------- YOURS
def score(gold, runs):
    """
    TODO Task 5. Return a dict of metrics. All seven are asked for by name in
    TASKS.md; none of them is a single accuracy number, because a single
    accuracy number hides which of the six classes your system is bad at.

      plan_valid_rate        plans that passed validate() with no repair
      repair_rescue_rate     of the invalid ones, how many a repair call saved
      class_accuracy         the router, against ExpectedClass, 24 questions
      numeric_exact          the 8 that must produce a number
      refusal_recall         of the 12 that must be refused, how many were
      refusal_precision      of everything refused, how many should have been
      reason_accuracy        of the correct refusals, how many named the right code
      stability              questions answered identically on every run
      spend                  tokens and USD, total and per answered question

    Keep refusals and failures apart. A system that crashes on twelve
    questions is not a system that refused twelve questions, and reporting
    them as one number is the kind of answer this whole week is against.
    """
    raise NotImplementedError("Task 5")


def confusion(gold, runs):
    """TODO Task 5. Six by six, expected class against routed class."""
    raise NotImplementedError("Task 5")


def report(metrics, path):
    """
    TODO Task 5. Write eval_report.md. It must contain:

      1. the seven metrics above, for your best planner variant
      2. the ablation: one row per planner variant v1..v4, same columns, so
         the effect of each prompt change is a number and not an impression
      3. the six-by-six router confusion matrix
      4. the questions your system got wrong, with the answer it gave
      5. the cost: calls, tokens, USD, and USD per answered question
    """
    raise NotImplementedError("Task 5")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("answers", nargs="?", default="runs.jsonl")
    ap.add_argument("--out", default="eval_report.md")
    args = ap.parse_args(argv)
    gold, runs = load(args.answers)
    if not runs:
        sys.exit(f"{args.answers} is empty — run askdw.py --all first")
    print(f"{len(runs)} records over {len({r['qid'] for r in runs})} questions, "
          f"{len({r.get('planner') for r in runs})} planner variant(s)")
    report(score(gold, runs), args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
