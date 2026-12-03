"""Measure unrestricted cash-floor breaches on committed, dated movements."""
import argparse
import json
from datetime import date
from itertools import groupby
from pathlib import Path


def whole_dollars(value):
    if type(value) is not int:
        raise ValueError("Cash amounts must be whole dollars")
    return value


def analyze(case):
    floor = whole_dollars(case["cash_floor"])
    opening = case["opening"]
    unrestricted, restricted = map(whole_dollars, (opening["unrestricted"], opening["restricted"]))
    if min(floor, unrestricted, restricted) < 0:
        raise ValueError("Negative floor or opening balance")
    as_of, horizon = map(date.fromisoformat, (case["as_of"], case["horizon"]))
    if horizon < as_of:
        raise ValueError("Horizon precedes opening balance")

    events = {}
    for event in case["events"]:
        key = event["id"]
        if not key or key in events:
            raise ValueError(f"Duplicate or empty event ID: {key}")
        if event["status"] not in {"committed", "conditional"}:
            raise ValueError(f"Invalid status: {key}")
        when = date.fromisoformat(event["date"])
        if not as_of <= when <= horizon:
            raise ValueError(f"Event outside modeled horizon: {key}")
        events[key] = {
            **event,
            "when": when,
            "unrestricted": whole_dollars(event["unrestricted"]),
            "restricted": whole_dollars(event["restricted"]),
        }
        if "settlement_order" in event and (
                type(event["settlement_order"]) is not int or event["settlement_order"] < 0):
            raise ValueError(f"Invalid settlement order: {key}")

    def project(scenario_name, status, dated_events):
        cash, held = unrestricted, restricted
        excluded = [event["id"] for event in dated_events if event["status"] == "conditional"]
        committed = [event for event in dated_events if event["status"] == "committed"]
        committed.sort(key=lambda event: event["when"])
        ordered = []
        for when, events_in_day in groupby(committed, key=lambda event: event["when"]):
            group = list(events_in_day)
            if all("settlement_order" in event for event in group):
                ranks = {event["settlement_order"] for event in group}
                if len(ranks) != len(group):
                    raise ValueError(f"Duplicate settlement rank: {when}")
                group.sort(key=lambda event: event["settlement_order"])
            else:
                # With incomplete evidence, stress cash out before cash in.
                group.sort(key=lambda event: event["unrestricted"] >= 0)
            ordered.extend(group)
        movements = [{"date": as_of.isoformat(), "id": "opening", "unrestricted": cash,
                      "restricted": held, "support_due": max(0, floor - cash)}]
        for event in ordered:
            cash += event["unrestricted"]
            held += event["restricted"]
            if held < 0:
                raise ValueError(f"Restricted cash overdraw: {event['id']}")
            movements.append({
                "date": event["when"].isoformat(), "id": event["id"], "unrestricted": cash,
                "restricted": held, "support_due": max(0, floor - cash),
            })

        breaches = [m for m in movements if m["support_due"]]
        trough = min(movements, key=lambda m: m["unrestricted"])
        return {
            "scenario": scenario_name, "status": status, "excluded_conditional_events": excluded,
            "trough": trough, "first_breach": breaches[0] if breaches else None,
            "support_through_horizon": trough["support_due"],
            "closing_unrestricted": cash, "closing_restricted": held,
            "closing_total_cash": cash + held, "movements": movements,
            "clears_committed_floor": status == "committed" and not breaches,
        }

    results = {"current": project("current", "committed", list(events.values()))}
    for name, scenario in case.get("scenarios", {}).items():
        if name == "current" or scenario["status"] not in {"committed", "conditional"}:
            raise ValueError(f"Invalid scenario: {name}")
        original = scenario["event_id"]
        when = date.fromisoformat(scenario["date"])
        if original not in events or not as_of <= when <= horizon:
            raise ValueError(f"Invalid scenario movement: {name}")
        moved = dict(events[original], when=when)
        if when != events[original]["when"]:
            moved.pop("settlement_order", None)
        dated = [moved if key == original else event for key, event in events.items()]
        results[name] = project(name, scenario["status"], dated)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    arguments = parser.parse_args()
    case = json.loads(arguments.case.read_text(encoding="utf-8"))
    print(json.dumps(analyze(case), indent=2))
