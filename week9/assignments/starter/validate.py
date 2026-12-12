"""
validate.py — the gate between a model's plan and the warehouse.
PART GIVEN, PART YOURS. This file is where Task 2's marks are.

Four rules are written for you, as worked examples of the shape. They catch
the obvious failures: a measure that does not exist, a column that does not
exist, a month that is not loaded, a grouping the contract does not allow.

They are not enough. Run the gold set through the pipeline with only these
four in place and eight questions come back wrong — four of them with a number
that reconciles, two of them with no rows at all. Your job is to find out why,
decide what rule would have stopped it, and write it here.

Write it HERE, and not in the prompt. A rule in a prompt is a request to a
model that is reasoning hard about a question. A rule in this file is a rule.

Every rule returns a list of Violation. An empty list means the plan runs.
A violation means the plan does not run, and the system either repairs the
plan (one more call, with the violation in the prompt) or tells the person
asking what it cannot answer and why.
"""

import json
import os
from dataclasses import dataclass

VERSIONED_DIMENSIONS = {"DimCustomer"}      # dimensions that keep history


@dataclass
class Violation:
    code: str
    message: str
    fix: str = ""

    def __str__(self):
        return f"[{self.code}] {self.message}" + (f"  Fix: {self.fix}" if self.fix else "")


def load_contract(data_dir="data"):
    with open(os.path.join(data_dir, "schema_card.json"), encoding="utf-8") as fh:
        card = json.load(fh)
    with open(os.path.join(data_dir, "plan_schema.json"), encoding="utf-8") as fh:
        plan_schema = json.load(fh)
    fields = {}
    for dim in card["dimensions"]:
        for attr in dim["attributes"]:
            fields[f"{dim['name']}.{attr}"] = dim
    return {"card": card, "plan_schema": plan_schema, "fields": fields}


def referenced_fields(plan):
    """Every Dimension.Attribute the plan touches, in group_by and in filters."""
    out = list(plan.get("group_by") or [])
    out += [f["field"] for f in (plan.get("filters") or [])]
    return out


# ============================================================ RULES: GIVEN (4)
def r1_measure_exists(plan, contract, measures):
    name = plan.get("measure")
    if name not in measures:
        defined = ", ".join(sorted(measures)) or "none"
        return [Violation("R1_NO_SUCH_MEASURE",
                          f"{name!r} is not defined in measures.yaml",
                          f"use one of: {defined}")]
    return []


def r2_fields_exist(plan, contract, measures):
    bad = []
    for field in referenced_fields(plan):
        if field not in contract["fields"]:
            dim = field.split(".")[0] if "." in field else field
            known = sorted(k for k in contract["fields"] if k.startswith(dim + "."))
            bad.append(Violation(
                "R2_NO_SUCH_FIELD",
                f"{field!r} is not in this warehouse",
                f"attributes on {dim}: {', '.join(a.split('.')[1] for a in known) or 'none'}"))
    return bad


def r3_period_is_loaded(plan, contract, measures):
    loaded = contract["card"]["loaded_periods"]
    out = []
    for key in ("period", "compare_to"):
        block = plan.get(key)
        if block and block.get("month") not in loaded:
            out.append(Violation(
                "R3_PERIOD_NOT_LOADED",
                f"{key} is {block.get('month')!r}, which is not loaded",
                f"loaded periods: {', '.join(loaded)}"))
    return out


def r4_grouping_is_allowed(plan, contract, measures):
    spec = measures.get(plan.get("measure"))
    if not spec:
        return []
    allowed = set(spec.get("by") or [])
    out = []
    for field in plan.get("group_by") or []:
        dim = field.split(".")[0]
        if dim not in allowed and dim != "DimOriginCity":
            out.append(Violation(
                "R4_GROUPING_NOT_ALLOWED",
                f"{plan['measure']} may not be grouped by {dim}",
                f"the contract allows: {', '.join(sorted(allowed))}"))
    if len(plan.get("group_by") or []) > 2:
        out.append(Violation("R4_TOO_MANY_GROUPS",
                             "at most two grouping levels", "drop one"))
    return out


# ============================================================= RULES: YOURS
#
# Three rules belong here. None of them is about a column that does not exist
# or a month that is not loaded — those are already covered above. All three
# are about a plan that is perfectly well formed and answers the wrong
# question.
#
# You are not told what they are. You are told how to find them: run the eight
# numeric questions in questions_gold.csv through your pipeline, compare every
# answer with the expected column, and look hard at the four that are wrong
# and at the two that come back with no rows.
#
# Worked example, so nobody is stuck: Q06 asks how much the Electronics sector
# shipped in March. The expected answer is 412,400 kg on 28 rows. Run the plan
# a planner emits for it and the engine returns NO ROWS. Nothing is broken.
# Open data/dims/DimCustomer.csv, find CU-123, and read both of its rows.
#
# Each rule you add is worth marks for the rule AND for the sentence in your
# report that says why it could not have lived in the prompt.

def r5_your_rule(plan, contract, measures):
    raise NotImplementedError("Task 2")


def r6_your_rule(plan, contract, measures):
    raise NotImplementedError("Task 2")


def r7_your_rule(plan, contract, measures):
    raise NotImplementedError("Task 2")


GIVEN_RULES = [r1_measure_exists, r2_fields_exist, r3_period_is_loaded,
               r4_grouping_is_allowed]
YOUR_RULES = []          # add r5_your_rule, r6_your_rule, r7_your_rule here


def validate(plan, contract, measures):
    """Every violation, not just the first. A repair call fixes more in one go."""
    if not isinstance(plan, dict):
        return [Violation("R0_NOT_AN_OBJECT", "the model did not return a JSON object")]
    unknown = set(plan) - set(contract["plan_schema"]["properties"])
    if unknown:
        return [Violation("R0_UNKNOWN_KEYS",
                          f"keys not in plan_schema.json: {sorted(unknown)}",
                          "emit only the documented keys")]
    out = []
    for rule in GIVEN_RULES + YOUR_RULES:
        out += rule(plan, contract, measures)
    return out
