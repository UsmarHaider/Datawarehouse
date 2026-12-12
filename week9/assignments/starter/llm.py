"""
llm.py — one call to one model, and the bookkeeping around it.
GIVEN TO YOU, COMPLETE. You are not marked on this file; you are marked on
what you send through it.

Read it anyway. Five things in here are the whole of "how an LLM call works",
and they come up in the quick check:

  1. a call is one HTTP request. There is no session, no memory, no state. If
     the model is to know the schema, the schema travels in the request, every
     time.
  2. the system prompt is the stable part and goes first; the question is the
     volatile part and goes last. That ordering is what makes the cache work,
     and the cache is why four calls per question is affordable.
  3. `output_config.format` constrains the SHAPE of the reply to a JSON schema.
     It does not constrain the MEANING. A schema-valid plan can still answer a
     different question than the one that was asked, and that is Task 2.
  4. there is no temperature to set. The current models do not take one. You
     cannot make a model deterministic, which is why Task 5 measures stability
     instead of assuming it.
  5. every call returns a token count. Four calls a question, times 24
     questions, times three runs, times four prompt variants, is a number you
     should be able to state before you press go.

Providers:

    anthropic   the Claude API. pip install anthropic, then either
                `ant auth login` or export ANTHROPIC_API_KEY.
    ollama      a model running on your own machine, free, no account.
                Install Ollama, then: ollama pull llama3.2
    mock        no network. Returns canned, deliberately imperfect replies so
                you can build and test the pipeline before you spend anything.
                Never valid as a graded run — see TASKS.md.

Usage:

    llm = LLM(provider="anthropic")
    out = llm.json(system=SCHEMA_CARD, user=question, schema=PLAN_SCHEMA,
                   label="plan")
    print(out.data, out.input_tokens, out.output_tokens)
"""

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

# Claude API prices, USD per million tokens, from the Anthropic pricing page.
# Quoted so your cost column is arithmetic and not a guess. Check them before
# you report a figure; prices change and this file does not.
PRICES = {
    "claude-opus-5-5":  {"in": 4.00, "out": 20.00, "cache_read": 0.20},
    "claude-sonnet-5-5": {"in": 2.00, "out": 10.00, "cache_read": 0.10},
    "claude-haiku-5-5": {"in": 0.10, "out": 0.50, "cache_read": 0.01},
}
DEFAULT_MODEL = "claude-opus-5-5"


@dataclass
class Reply:
    text: str
    data: object = None
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    model: str = ""
    label: str = ""
    seconds: float = 0.0
    raw_json_error: str = ""

    @property
    def usd(self):
        p = PRICES.get(self.model)
        if not p:
            return 0.0
        return (self.input_tokens * p["in"]
                + self.output_tokens * p["out"]
                + self.cache_read_tokens * p["cache_read"]) / 1_000_000


@dataclass
class LLM:
    provider: str = "mock"
    model: str = DEFAULT_MODEL
    effort: str = "medium"
    max_tokens: int = 2048          # these replies are small JSON objects on purpose
    calls: list = field(default_factory=list)

    # ------------------------------------------------------------------ public
    def json(self, system, user, schema=None, label="", retries=2):
        """
        One call that must come back as a JSON object.

        `schema` is passed to the provider where the provider supports
        constrained output. Where it does not, the schema still travels in the
        prompt — which is the difference between a guarantee and a request, and
        is worth a sentence in your report.
        """
        reply = self.text(system, user, label=label, schema=schema, retries=retries)
        reply.data, reply.raw_json_error = _parse_json(reply.text)
        return reply

    def text(self, system, user, label="", schema=None, retries=2):
        started = time.time()
        last = None
        for attempt in range(retries + 1):
            try:
                reply = getattr(self, f"_{self.provider}")(system, user, schema)
                break
            except _Retryable as exc:
                last = exc
                time.sleep(1.5 * (attempt + 1))
            except AttributeError:
                raise SystemExit(f"unknown provider {self.provider!r}; "
                                 f"use anthropic, ollama or mock")
        else:
            raise SystemExit(f"{self.provider} failed after {retries + 1} tries: {last}")
        reply.label = label
        reply.seconds = round(time.time() - started, 3)
        self.calls.append(reply)
        return reply

    def spend(self):
        return {
            "calls": len(self.calls),
            "input_tokens": sum(c.input_tokens for c in self.calls),
            "output_tokens": sum(c.output_tokens for c in self.calls),
            "cache_read_tokens": sum(c.cache_read_tokens for c in self.calls),
            "usd": round(sum(c.usd for c in self.calls), 6),
            "seconds": round(sum(c.seconds for c in self.calls), 2),
        }

    # --------------------------------------------------------------- providers
    def _anthropic(self, system, user, schema):
        try:
            import anthropic
        except ImportError:
            raise SystemExit("pip install anthropic")
        client = anthropic.Anthropic()
        kwargs = dict(
            model=self.model,
            max_tokens=self.max_tokens,
            # The stable prefix, cached. Everything volatile is in `messages`.
            system=[{"type": "text", "text": system,
                     "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": user}],
            output_config={"effort": self.effort},
        )
        if schema is not None:
            kwargs["output_config"]["format"] = {"type": "json_schema", "schema": schema}
        try:
            resp = client.messages.create(**kwargs)
        except anthropic.AuthenticationError:
            raise SystemExit("no credentials: run `ant auth login` or set ANTHROPIC_API_KEY")
        except anthropic.BadRequestError as exc:
            raise SystemExit(f"the API rejected the request: {exc}")
        except anthropic.RateLimitError as exc:
            raise _Retryable(exc)
        except anthropic.APIConnectionError as exc:
            raise _Retryable(exc)
        except anthropic.APIStatusError as exc:
            if exc.status_code >= 500:
                raise _Retryable(exc)
            raise SystemExit(f"API error {exc.status_code}: {exc}")
        if resp.stop_reason == "refusal":
            return Reply(text="", model=self.model,
                         raw_json_error="the model declined to answer this request")
        text = "".join(b.text for b in resp.content if b.type == "text")
        u = resp.usage
        return Reply(text=text, model=self.model,
                     input_tokens=u.input_tokens, output_tokens=u.output_tokens,
                     cache_read_tokens=getattr(u, "cache_read_input_tokens", 0) or 0)

    def _ollama(self, system, user, schema):
        body = {"model": self.model, "stream": False,
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}]}
        if schema is not None:
            body["format"] = schema          # Ollama takes a JSON schema here
        req = urllib.request.Request(
            os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/chat",
            data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as fh:
                out = json.load(fh)
        except urllib.error.URLError as exc:
            raise _Retryable(exc)
        return Reply(text=out["message"]["content"], model=self.model,
                     input_tokens=out.get("prompt_eval_count", 0),
                     output_tokens=out.get("eval_count", 0))

    def _mock(self, system, user, schema):
        """
        Canned replies, for building the pipeline with no account and no bill.

        They are deliberately imperfect in the ways a real model is imperfect:
        the plan it returns for a customer question has no `as_of`, and one
        reply is wrapped in a code fence so your JSON parsing has to cope.
        A graded run is not a mock run.
        """
        q = user.lower()
        if "classify" in system.lower() or "route" in system.lower():
            cls = "answerable"
            for needle, c in (("driver", "no_such_attribute"), ("tier", "no_such_attribute"),
                              ("fuel", "no_such_attribute"), ("container", "no_such_attribute"),
                              ("lane", "unsupportable"), ("leg", "out_of_grain"),
                              ("this month", "ambiguous")):
                if needle in q:
                    cls = c
            return Reply(text=json.dumps({"class": cls, "reason": "mock router"}),
                         model="mock", input_tokens=len(system) // 4,
                         output_tokens=12)
        measure = "cost_per_kg" if "per kilogram" in q or "per kg" in q else (
            "total_cost" if "spend" in q or "cost" in q else "total_kg")
        plan = {"measure": measure, "period": {"month": "2026-03"},
                "group_by": ["DimMode.ModeName"] if "by mode" in q else [],
                "filters": [], "as_of": None,
                "compare_to": None, "order_by": None, "limit": None}
        if "province" in q:
            plan["group_by"] = ["DimCustomer.HQProvince"]
        text = json.dumps(plan)
        if "narrate" in system.lower() or "answer card" in system.lower():
            text = "Mock narration: the number is the number."
        elif "critique" in system.lower():
            text = "```json\n" + json.dumps(
                {"supported": True, "violations": []}) + "\n```"
        return Reply(text=text, model="mock", input_tokens=len(system) // 4,
                     output_tokens=max(12, len(text) // 4))


class _Retryable(Exception):
    pass


def _parse_json(text):
    """
    Models wrap JSON in prose and code fences. Strip what we can, and report
    the failure rather than hiding it — the rate at which this fails is one of
    the numbers Task 5 asks for.
    """
    if not text.strip():
        return None, "empty reply"
    fenced = re.search(r"```(?:json)?\s*(.+?)```", text, re.S)
    candidate = fenced.group(1) if fenced else text
    start, end = candidate.find("{"), candidate.rfind("}")
    if start != -1 and end > start:
        candidate = candidate[start:end + 1]
    try:
        return json.loads(candidate), ""
    except json.JSONDecodeError as exc:
        return None, f"{exc.__class__.__name__}: {exc}"
