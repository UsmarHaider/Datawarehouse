"""
engine.py — the deterministic half of askdw. GIVEN TO YOU, COMPLETE.

No language model touches a number in this file. It takes a plan that has
already been validated, executes it over the star, and returns the rows plus a
coverage block. Everything it does is something you were marked on in Weeks 3
to 7: LEFT joins, surrogate keys, the Unknown member, SUM over SUM.

Two behaviours in here are the week, so read them before you write a prompt:

  1. `as_of`. DimCustomer carries one row per VERSION of a customer and a
     durable CustomerKey. Resolving a fact row to a customer therefore needs a
     date. If the plan's `as_of` is null, this engine uses whichever version is
     flagged current — the newest description of the customer, applied to old
     freight. It does not warn you. It cannot: from in here, a plan with no
     date is a perfectly well-formed plan.

  2. an empty answer is not a zero. If the filters match no rows at all, the
     value comes back None and result["empty"] is True. "No rows matched" and
     "the total was zero" are different sentences, and only one of them is
     true. The whole of Task 2 turns on which one your system says.

  3. the floor. `measures.yaml` gives cost_per_kg a floor of 10. A group with
     fewer rows than the floor comes back with value None and is listed under
     result["floor"]["suppressed"]. The floor lives here, where the planner
     cannot reach it, and not in a prompt, where it would be a request.

Usage:

    wh = load_warehouse("data")
    result = execute({"measure": "cost_per_kg", "period": {"month": "2026-03"},
                      "group_by": ["DimMode.ModeName"], "filters": [],
                      "as_of": None}, wh)
"""

import csv
import os

try:
    import yaml
except ImportError:                                           # pragma: no cover
    raise SystemExit("This needs PyYAML:  pip install -r requirements.txt")

UNKNOWN = -1
FOREVER = "9999-12-31"

# Dimension.Attribute -> (which fact column holds the key, which dim to read)
DIM_BY_FACT_KEY = {
    "DimMode": "ModeKey",
    "DimStatus": "StatusKey",
    "DimRoute": "RouteKey",
    "DimDate": "DateKey",
    "DimCustomer": "CustomerKey",
    "DimCity": "DestCityKey",          # "city" means destination unless asked otherwise
    "DimOriginCity": "OriginCityKey",
}

FACT_FILES = {"2026-02": "FactShipment_Feb.csv", "2026-03": "FactShipment_March.csv"}
INT_COLUMNS = ("ShipmentKey", "DateKey", "OriginCityKey", "DestCityKey", "RouteKey",
               "ModeKey", "StatusKey", "CustomerKey", "WeightKG", "FreightCostPKR")


class PlanError(ValueError):
    """The engine was handed a plan it cannot execute."""


# ------------------------------------------------------------------- loading
def _read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_warehouse(data_dir="data"):
    facts = {}
    for period, name in FACT_FILES.items():
        rows = _read(os.path.join(data_dir, name))
        for r in rows:
            for c in INT_COLUMNS:
                r[c] = int(r[c])
        facts[period] = rows

    d = os.path.join(data_dir, "dims")
    dims = {
        "DimMode": {int(r["ModeKey"]): r for r in _read(os.path.join(d, "DimMode.csv"))},
        "DimStatus": {int(r["StatusKey"]): r for r in _read(os.path.join(d, "DimStatus.csv"))},
        "DimRoute": {int(r["RouteKey"]): r for r in _read(os.path.join(d, "DimRoute.csv"))},
        "DimDate": {int(r["DateKey"]): r for r in _read(os.path.join(d, "DimDate.csv"))},
        "DimCity": {int(r["CityKey"]): r for r in _read(os.path.join(d, "DimCity.csv"))},
    }
    dims["DimOriginCity"] = dims["DimCity"]

    versions = _read(os.path.join(d, "DimCustomer.csv"))
    for v in versions:
        v["CustomerKey"] = int(v["CustomerKey"])

    with open(os.path.join(data_dir, "measures.yaml"), encoding="utf-8") as fh:
        measures = yaml.safe_load(fh) or {}

    audit = {r["Stage"]: int(r["Rows"]) for r in _read(os.path.join(data_dir, "load_audit.csv"))}

    return {"facts": facts, "dims": dims, "customer_versions": versions,
            "measures": measures, "audit": audit}


def customers_at(wh, as_of):
    """
    CustomerKey -> the one version of that customer in force on `as_of`.

    as_of None is the engine's default and means "whatever is current". That
    default is not neutral: it answers a question about March with May's
    description of the customer.
    """
    out = {}
    for v in wh["customer_versions"]:
        in_force = (v["IsCurrent"] == "Yes") if as_of is None else (
            v["ValidFrom"] <= as_of <= v["ValidTo"])
        if in_force:
            if v["CustomerKey"] in out:
                raise PlanError(f"two versions of CustomerKey {v['CustomerKey']} in force")
            out[v["CustomerKey"]] = v
    return out


# ------------------------------------------------------------------ resolving
def _attribute(field):
    if "." not in field:
        raise PlanError(f"{field!r} is not Dimension.Attribute")
    dim, attr = field.split(".", 1)
    if dim not in DIM_BY_FACT_KEY:
        raise PlanError(f"no dimension named {dim!r}")
    return dim, attr


def _reader(wh, field, customers):
    """A function from a fact row to the value of `field`, LEFT-joined."""
    dim, attr = _attribute(field)
    key_col = DIM_BY_FACT_KEY[dim]
    table = customers if dim == "DimCustomer" else wh["dims"][dim]

    def read(row):
        member = table.get(row[key_col])
        if member is None:
            return "Unknown"                 # LEFT join: the row survives, labelled
        if attr not in member:
            raise PlanError(f"{dim} has no attribute {attr!r}")
        return member[attr]

    return read


# ----------------------------------------------------------------- execution
def _aggregate(rows):
    return {"n": len(rows),
            "kg": sum(r["WeightKG"] for r in rows),
            "pkr": sum(r["FreightCostPKR"] for r in rows)}


def _value(measure_name, spec, agg):
    expr = spec["expr"].replace(" ", "")
    if expr == "SUM(WeightKG)":
        return agg["kg"]
    if expr == "SUM(FreightCostPKR)":
        return agg["pkr"]
    if expr == "SUM(FreightCostPKR)/SUM(WeightKG)":
        return None if agg["kg"] == 0 else agg["pkr"] / agg["kg"]
    if expr in ("COUNT(*)", "COUNT(ShipmentKey)"):
        return agg["n"]
    raise PlanError(
        f"measure {measure_name!r} has expression {spec['expr']!r}, which this engine "
        f"does not implement. Add it here, once, or change the contract.")


def _one_period(plan, wh, period, customers):
    measure_name = plan["measure"]
    spec = wh["measures"].get(measure_name)
    if spec is None:
        raise PlanError(f"no measure named {measure_name!r} in measures.yaml")

    rows = list(wh["facts"].get(period, []))
    scanned = len(rows)

    for f in plan.get("filters") or []:
        read = _reader(wh, f["field"], customers)
        want = f["value"]
        if f["op"] == "=":
            rows = [r for r in rows if read(r) == want]
        elif f["op"] == "!=":
            rows = [r for r in rows if read(r) != want]
        else:
            raise PlanError(f"operator {f['op']!r} is not in the plan schema")

    floor = int(spec.get("floor", 1))
    group_by = list(plan.get("group_by") or [])
    readers = [_reader(wh, g, customers) for g in group_by]

    suppressed = []
    if group_by:
        buckets = {}
        for r in rows:
            buckets.setdefault(tuple(rd(r) for rd in readers), []).append(r)
        out = []
        for labels, bucket in buckets.items():
            agg = _aggregate(bucket)
            if 0 < agg["n"] < floor:
                suppressed.append({"labels": dict(zip(group_by, labels)), "n": agg["n"],
                                   "floor": floor})
                value = None
            else:
                value = _value(measure_name, spec, agg)
            out.append({**dict(zip(group_by, labels)), "value": value, **agg})
        order = plan.get("order_by") or "value_desc"
        out.sort(key=lambda x: (x["value"] is None,
                               -(x["value"] or 0) if order == "value_desc" else (x["value"] or 0)))
        limit = plan.get("limit")
        if limit:
            out = out[:limit]
    else:
        agg = _aggregate(rows)
        if agg["n"] == 0:
            value = None
        elif agg["n"] < floor:
            value = None
            suppressed.append({"labels": {}, "n": agg["n"], "floor": floor})
        else:
            value = _value(measure_name, spec, agg)
        out = [{"value": value, **agg}]

    total = _aggregate(rows)
    return {
        "rows": out,
        "grand": {"value": _value(measure_name, spec, total) if total["n"] else None, **total},
        "scanned": scanned,
        "empty": total["n"] == 0,
        "floor": {"applied": floor, "suppressed": suppressed},
    }


def execute(plan, wh):
    """Run a validated plan. Returns a result dict; raises PlanError on a bad plan."""
    for required in ("measure", "period", "group_by", "filters", "as_of"):
        if required not in plan:
            raise PlanError(f"plan is missing {required!r}")

    as_of = plan["as_of"]
    customers = customers_at(wh, as_of)
    period = plan["period"]["month"]
    if period not in wh["facts"]:
        raise PlanError(f"no fact table loaded for {period}; loaded: "
                        f"{sorted(wh['facts'])}")

    spec = wh["measures"][plan["measure"]]
    main = _one_period(plan, wh, period, customers)

    result = {
        "measure": plan["measure"],
        "kind": spec["kind"],
        "unit": spec["unit"],
        "period": period,
        "as_of_used": as_of if as_of else "current versions (no as_of in the plan)",
        "group_by": list(plan.get("group_by") or []),
        "filters": list(plan.get("filters") or []),
        "join_rule": spec.get("joins", "LEFT"),
        **main,
    }

    cmp_to = plan.get("compare_to")
    if cmp_to:
        other = cmp_to["month"]
        if other not in wh["facts"]:
            raise PlanError(f"no fact table loaded for {other}")
        before = _one_period(plan, wh, other, customers)
        result["compare_to"] = {"period": other, **before}

    result["coverage"] = coverage(wh, period, customers, main)
    return result


def coverage(wh, period, customers, main):
    """
    What the answer does not cover. Reported as numbers, never as silence.

    Kept on separate axes on purpose: a row with no lane and a row with no
    status are two different failures, and adding them produces a number that
    describes neither.
    """
    rows = wh["facts"][period]
    axes = {}
    for dim, key_col in (("DimRoute", "RouteKey"), ("DimStatus", "StatusKey"),
                         ("DimCustomer", "CustomerKey"), ("DimOriginCity", "OriginCityKey")):
        bad = [r for r in rows if r[key_col] == UNKNOWN]
        if bad:
            axes[dim] = {"rows": len(bad),
                         "kg": sum(r["WeightKG"] for r in bad),
                         "pkr": sum(r["FreightCostPKR"] for r in bad)}
    unresolved = [r for r in rows if r["CustomerKey"] not in customers]
    return {
        "period_rows": len(rows),
        "rows_in_answer": main["grand"]["n"],
        "unknown_member_by_axis": axes,
        "credit_notes": sum(1 for r in rows if r["FreightCostPKR"] < 0),
        "customer_keys_with_no_version_in_force": len({r["CustomerKey"] for r in unresolved}),
        "note": ("Axes are reported separately. Do not add them: in March, 14 rows have no "
                 "resolvable lane and 7 have no recognised status, and no row has both."),
    }
