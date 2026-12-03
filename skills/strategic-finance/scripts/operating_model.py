"""Replay a monthly operating financial model from versioned inputs."""

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Drivers:
    month: str
    eligible: int
    bookings: int
    cancelled: int
    churn: int
    slots: int
    usage_per_live: int
    price: int
    variable_cost: int
    compute_floor: int
    payroll: int
    commission: int
    integration: int
    savings: int


@dataclass(frozen=True)
class Opening:
    cash: int
    receivables: int
    live: int
    backlog: int


@dataclass(frozen=True)
class Result:
    month: str
    bookings: int
    deployed: int
    backlog: int
    live: int
    usage: int
    revenue: int
    gross_profit: int
    gross_margin_pct: float | None
    contribution: int
    collections: int
    receivables: int
    cash: int


class InfeasibleFlow(ValueError):
    """A cancellation or churn count requires unavailable customers."""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def driver_rows(records):
    rows = [Drivers(**record) for record in records]
    for row in rows:
        require(all(type(value) is int and value >= 0
                    for field, value in asdict(row).items() if field != "month"),
                f"{row.month}: drivers must be nonnegative integers")
        require(row.bookings <= row.eligible,
                f"{row.month}: bookings exceed the eligible population")
    months = [row.month for row in rows]
    require(bool(months) and len(set(months)) == len(months)
            and months == sorted(months), "Periods must be unique and ordered")
    dates = [date.fromisoformat(f"{month}-01") for month in months]
    indices = [period.year * 12 + period.month for period in dates]
    require(indices == list(range(indices[0], indices[0] + len(indices))),
            "Periods must be consecutive calendar months")
    return rows


def project(opening, rows):
    """Calculate each month. Invoices equal revenue and collect one period later."""
    require(all(type(value) is int and value >= 0 for value in asdict(opening).values()),
            "Opening balances must be nonnegative integers")
    cash, receivables, live, backlog = (
        opening.cash, opening.receivables, opening.live, opening.backlog
    )
    results = []
    for row in rows:
        if row.cancelled > backlog + row.bookings:
            raise InfeasibleFlow(f"{row.month}: cancellations exceed work available")
        if row.churn > live:
            raise InfeasibleFlow(f"{row.month}: churn exceeds opening live customers")
        available = backlog + row.bookings - row.cancelled
        deployed = min(available, row.slots)
        backlog = available - deployed
        live = live - row.churn + deployed
        usage = live * row.usage_per_live
        revenue = usage * row.price
        compute = max(row.compute_floor, usage * row.variable_cost)
        gross_profit = revenue - compute
        expense = row.payroll + row.bookings * row.commission + row.integration
        contribution = gross_profit - expense + row.savings
        collections = receivables
        cash += collections - compute - expense + row.savings
        receivables = revenue
        gross_margin = round(100 * gross_profit / revenue, 2) if revenue else None
        results.append(Result(row.month, row.bookings, deployed, backlog, live, usage,
                              revenue, gross_profit, gross_margin, contribution,
                              collections, receivables, cash))
    return results


def snapshot_hash(opening, rows):
    snapshot = {"opening": asdict(opening), "rows": rows}
    payload = json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def summarize(rows, opening_cash):
    low = min(enumerate([opening_cash, *(row.cash for row in rows)]),
              key=lambda item: item[1])
    return {
        "bookings": sum(row.bookings for row in rows),
        "deployed": sum(row.deployed for row in rows),
        "ending_backlog": rows[-1].backlog,
        "revenue": sum(row.revenue for row in rows),
        "gross_profit": sum(row.gross_profit for row in rows),
        "contribution": sum(row.contribution for row in rows),
        "ending_receivables": rows[-1].receivables,
        "cash_low": low[1],
        "cash_low_period": rows[low[0] - 1].month if low[0] else "opening",
        "ending_cash": rows[-1].cash,
    }


def revenue_bridge(opening, reference, current):
    """Ordered replacements allocate interactions to the later replacement step."""
    def replace_fields(fields):
        mixed = [asdict(row) for row in reference]
        for target, updated in zip(mixed, current, strict=True):
            for field in fields:
                target[field] = getattr(updated, field)
        return sum(row.revenue for row in project(opening, driver_rows(mixed)))

    demand_fields = ("eligible", "bookings", "cancelled", "churn")
    reference_revenue = sum(row.revenue for row in project(opening, reference))
    current_revenue = sum(row.revenue for row in project(opening, current))
    deployed_revenue = replace_fields((*demand_fields, "slots"))
    try:
        demand_revenue = replace_fields(demand_fields)
    except InfeasibleFlow:
        bridge = {"demand_and_deployment_capacity": deployed_revenue - reference_revenue}
    else:
        bridge = {
            "demand": demand_revenue - reference_revenue,
            "deployment_capacity": deployed_revenue - demand_revenue,
        }
    bridge["usage_and_price"] = current_revenue - deployed_revenue
    return bridge


def analyze(case):
    opening = Opening(**case["opening"])
    versions = case["versions"]
    current_rows = driver_rows(versions["current_forecast"])
    months = [row.month for row in current_rows]
    floor = case["cash_floor"]
    require(type(floor) is int and floor >= 0, "Cash floor must be a nonnegative integer")
    baseline_names = {"approved_budget", "prior_forecast", "current_forecast"}
    allowed = baseline_names | {"approved_deal"}
    require(baseline_names <= versions.keys() <= allowed, "Invalid baseline versions")
    require(case["approved_budget_hash"] == snapshot_hash(opening, versions["approved_budget"]),
            "Approved budget differs from the frozen snapshot")
    if "approved_deal" in versions:
        require(case["approved_deal_hash"] == snapshot_hash(opening, versions["approved_deal"]),
                "Approved deal differs from the frozen snapshot")

    actuals = case["actuals"]
    require(len(actuals) < len(current_rows)
            and actuals == versions["current_forecast"][:len(actuals)],
            "Current forecast must preserve the closed actual periods")
    require(not actuals or case["as_of"] == actuals[-1]["month"],
            "As-of period does not match the last closed actual period")
    require(bool(actuals) or case["as_of"] is None, "Use a null cutoff before actuals")
    summarized = {}
    monthly = {}
    for name, records in versions.items():
        rows = driver_rows(records)
        require([row.month for row in rows] == months, f"{name}: periods differ")
        results = project(opening, rows)
        monthly[name] = [asdict(row) for row in results]
        summarized[name] = summarize(results, opening.cash)

    observed = case["observed_financials"]
    expected = monthly["current_forecast"][:len(actuals)]
    require(len(observed) == len(expected), "Closed periods need observed financials")
    for actual, modeled in zip(observed, expected, strict=True):
        key = ("month", "revenue", "collections", "cash")
        require(set(actual) == set(key), "Observed financials need month, revenue, collections and cash")
        require(all(actual[field] == modeled[field] for field in key),
                f"{actual['month']}: closed financials do not reconcile to modeled drivers")

    current = summarized["current_forecast"]
    starting_cash = expected[-1]["cash"] if actuals else opening.cash
    actions = {}
    for name, action in case["actions"].items():
        records = action["rows"]
        rows = driver_rows(records)
        require([row.month for row in rows] == months, f"{name}: periods differ")
        require(actuals == records[:len(actuals)], f"{name}: action rewrites actuals")
        require(type(action["evidence_accepted"]) is bool,
                f"{name}: evidence acceptance must be explicit")
        results = project(opening, rows)
        summary = summarize(results, opening.cash)
        delta = summary["contribution"] - current["contribution"]
        forecast_cash_low = min(starting_cash, *(row.cash for row in results[len(actuals):]))
        reasons = []
        if not action["evidence_accepted"]:
            reasons.append("Operating evidence is unconfirmed")
        if forecast_cash_low < floor:
            reasons.append("Projected cash crosses the floor")
        if delta <= 0:
            reasons.append("Incremental contribution is not positive in the modeled horizon")
        actions[name] = {
            "summary": summary,
            "incremental_contribution": delta,
            "incremental_ending_cash": summary["ending_cash"] - current["ending_cash"],
            "cash_low_from_cutoff": forecast_cash_low,
            "funding_gap": max(0, floor - forecast_cash_low),
            "eligible_for_approval": not reasons,
            "reasons": reasons,
        }

    bridges = {}
    for name, records in versions.items():
        if name != "current_forecast":
            bridges[name] = revenue_bridge(opening, driver_rows(records), current_rows)
    return {
        "as_of": case["as_of"],
        "cash_floor": floor,
        "versions": summarized,
        "last_closed_period": {
            name: rows[len(actuals) - 1] for name, rows in monthly.items()
        } if actuals else {},
        "revenue_bridges_to_current": bridges,
        "actions": actions,
        "monthly": monthly,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    case = json.loads(args.case.read_text(encoding="utf-8"))
    print(json.dumps(analyze(case), indent=2))


if __name__ == "__main__":
    main()
