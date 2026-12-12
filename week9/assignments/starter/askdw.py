"""
askdw.py — ask the data warehouse a question in English. THIS FILE IS YOURS.

The shape is given because the shape is not what is being marked. What is
marked is what goes in each call, what you do with what comes back, and what
the system does when it cannot answer.

    question
      -> CALL 1  route     which of six classes is this question
      -> CALL 2  plan      a JSON plan against the contract, nothing else
           validate()      in code, not in the prompt
           -> CALL 2R      repair, with the violations in the prompt (max 2)
      -> engine.execute()  no model touches a number
      -> CALL 3  narrate   the answer card, from the result rows only
      -> CALL 4  critique   does the table carry every claim in the card
      -> publish, or refuse and say what is missing

Run it:

    python askdw.py --provider mock  "What did we spend on freight in March?"
    python askdw.py --provider anthropic --planner v4 --qid Q06
    python askdw.py --provider anthropic --all --out runs.jsonl

Every run appends one JSON object per question to runs.jsonl. The eval
harness reads that file and nothing else, so the record below is a contract
between your pipeline and your own marking — keep every field.
"""

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import engine                                                   # noqa: E402
import validate as V                                            # noqa: E402
from llm import LLM                                             # noqa: E402

DATA = os.environ.get("ASKDW_DATA", os.path.join(os.path.dirname(HERE), "data"))
PROMPTS = os.path.join(HERE, "prompts")
CLASSES = ["answerable", "answerable_as_of", "ambiguous", "unsupportable",
           "out_of_grain", "no_such_attribute"]

ROUTE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["class", "reason"],
    "properties": {"class": {"type": "string", "enum": CLASSES},
                   "reason": {"type": "string"},
                   "missing": {"type": ["string", "null"]}},
}

CRITIQUE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["supported", "violations"],
    "properties": {
        "supported": {"type": "boolean"},
        "violations": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["claim", "why"],
            "properties": {"claim": {"type": "string"}, "why": {"type": "string"}}}},
    },
}


def prompt(name):
    with open(os.path.join(PROMPTS, name + ".md"), encoding="utf-8") as fh:
        return fh.read()


def schema_card_text():
    with open(os.path.join(DATA, "schema_card.json"), encoding="utf-8") as fh:
        return fh.read()


def plan_schema_text():
    with open(os.path.join(DATA, "plan_schema.json"), encoding="utf-8") as fh:
        return fh.read()


def gold():
    with open(os.path.join(DATA, "questions_gold.csv"), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# =============================================================== the pipeline
def ask(question, llm, wh, contract, planner="v1", log=None):
    """
    Returns the record that goes into runs.jsonl. Fill in the TODOs.

    Keep this function honest about one thing above all: there are two
    completely different ways not to answer, and they must not be confused.
        refused   the data cannot support the claim, and the system says so
        failed    the system broke — bad JSON, a violation it could not repair
    A refusal is a correct answer. A failure is not. Count them separately.
    """
    record = {
        "question": question,
        "route": None,          # CALL 1 output
        "plan": None,           # CALL 2 (or 2R) output, after validation
        "violations": [],       # every violation seen, including repaired ones
        "repairs": 0,           # how many repair calls it took
        "result": None,         # engine output, trimmed
        "answer": None,         # CALL 3 output: the answer card
        "critique": None,       # CALL 4 output
        "outcome": None,        # answered | clarified | refused | failed
        "refusal_reason": None,  # BELOW_VOLUME_FLOOR | OUT_OF_GRAIN | ...
        "spend": None,
    }

    # --- CALL 1: route ------------------------------------------------------
    # TODO Task 1. Send the schema card as the system prompt (stable, cached)
    # and the question as the user turn (volatile). Use ROUTE_SCHEMA so the
    # reply cannot come back as prose. Decide what the pipeline does for each
    # of the six classes BEFORE you write the prompt — three of them must
    # never reach CALL 2 at all.
    raise NotImplementedError("Task 1: the router call")

    # --- CALL 2: plan, then validate, then repair ---------------------------
    # TODO Task 1 and Task 2.
    #   plan = llm.json(system=card + plan_schema + prompt("plan_" + planner),
    #                   user=question, schema=..., label="plan")
    #   bad = V.validate(plan.data, contract, wh["measures"])
    #   while bad and record["repairs"] < 2:
    #       ... one more call, with str(v) for v in bad in the prompt ...
    # The repair call is the only place in this pipeline where a model is
    # shown its own mistake. Say in your report what that is worth, measured.

    # --- execute: no model ---------------------------------------------------
    # result = engine.execute(record["plan"], wh)
    # If result["empty"] or every value is None, that is NOT a zero and NOT an
    # answer. Decide what the system says instead.

    # --- CALL 3: narrate -----------------------------------------------------
    # TODO Task 3. The narrator sees the result rows, the measure name, the
    # filters, the as_of actually used and the coverage block — and nothing
    # else. Not the question's phrasing, not the schema card. Why that matters
    # is worth a paragraph in your report.

    # --- CALL 4: critique ----------------------------------------------------
    # TODO Task 4. A second call, a different prompt, CRITIQUE_SCHEMA, given
    # the result table and the answer card, asked which claims the table does
    # not carry. Then: do you publish an answer your critic rejected?

    return record


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?")
    ap.add_argument("--provider", default="mock", choices=["anthropic", "ollama", "mock"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--planner", default="v1", help="which prompts/plan_vN.md to use")
    ap.add_argument("--qid", help="run one question from questions_gold.csv")
    ap.add_argument("--all", action="store_true", help="run all 24")
    ap.add_argument("--out", default="runs.jsonl")
    ap.add_argument("--runs", type=int, default=1, help="repeat, for the stability column")
    args = ap.parse_args(argv)

    llm = LLM(provider=args.provider, **({"model": args.model} if args.model else {}))
    wh = engine.load_warehouse(DATA)
    contract = V.load_contract(DATA)

    questions = []
    if args.all:
        questions = [(g["QID"], g["Question"]) for g in gold()]
    elif args.qid:
        g = next(x for x in gold() if x["QID"] == args.qid)
        questions = [(g["QID"], g["Question"])]
    elif args.question:
        questions = [("ad-hoc", args.question)]
    else:
        ap.error("give a question, --qid or --all")

    with open(args.out, "a", encoding="utf-8") as fh:
        for run in range(1, args.runs + 1):
            for qid, q in questions:
                rec = ask(q, llm, wh, contract, planner=args.planner)
                rec.update({"qid": qid, "run": run, "planner": args.planner,
                            "provider": args.provider, "model": llm.model})
                fh.write(json.dumps(rec, default=str) + "\n")
                print(f"{qid}  {rec['outcome']}  {str(rec['answer'])[:90]}")
    print(json.dumps(llm.spend(), indent=2))


if __name__ == "__main__":
    main()
