"""Compare small indivisible portfolios on contribution, cash and staffed capacity."""
import argparse
import json
from itertools import combinations
from pathlib import Path


def analyze(case):
    windows = case["windows"]
    labels = [window["name"] for window in windows]
    options = {option["id"]: option for option in case["options"]}
    if not labels or len(set(labels)) != len(labels) or len(options) != len(case["options"]):
        raise ValueError("Use unique window labels and option IDs")
    if any(len(option["cash"]) != len(windows) or len(option["slots"]) != len(windows)
           for option in options.values()):
        raise ValueError("Every option needs a cash and staffing value for each window")

    proposed = case["payment_shift"]
    source = labels.index(proposed["from_window"])
    target = labels.index(proposed["to_window"])
    eligible_payment = -options[proposed["option"]]["cash"][source]
    amount = proposed["proposed_amount"]
    if not source < target or not 0 <= amount <= eligible_payment:
        raise ValueError("Shift must move a portion of the identified payment to a later window")
    if proposed["status"] not in {"committed", "conditional"}:
        raise ValueError("Shift must be committed or conditional")

    def assess(bundle, shift):
        balance = case["opening_cash"]
        views = []
        for index, window in enumerate(windows):
            balance += window["base_cash"] + sum(options[key]["cash"][index] for key in bundle)
            if proposed["option"] in bundle and shift:
                balance += shift * ((index == source) - (index == target))
            slots = sum(options[key]["slots"][index] for key in bundle)
            views.append({"window": window["name"], "closing_cash": balance,
                          "cash_gap": max(0, case["cash_floor"] - balance),
                          "slots": slots, "slot_cap": window["slots"]})
        feasible = all(not row["cash_gap"] and row["slots"] <= row["slot_cap"] for row in views)
        return {"options": list(bundle), "feasible": feasible, "windows": views,
                "contribution": sum(options[key]["incremental_contribution"] for key in bundle)}

    bundles = [bundle for size in range(len(options) + 1) for bundle in combinations(options, size)]

    def choose(shift):
        viable = [result for bundle in bundles if (result := assess(bundle, shift))["feasible"]]
        return max(viable, key=lambda result: result["contribution"], default=None)

    current = choose(0)
    shifted = choose(amount)
    if current and shifted["contribution"] == current["contribution"]:
        shifted = assess(current["options"], amount)
    frontier = []
    for bundle in bundles:
        before = assess(bundle, 0)
        if proposed["option"] not in bundle or (current and before["contribution"] <= current["contribution"]):
            continue
        if any(row["slots"] > row["slot_cap"] for row in before["windows"]):
            continue
        if any(row["cash_gap"] for i, row in enumerate(before["windows"]) if not source <= i < target):
            continue
        minimum_shift = max(row["cash_gap"] for row in before["windows"][source:target])
        if minimum_shift <= eligible_payment:
            frontier.append({"minimum_shift": minimum_shift, **assess(bundle, minimum_shift)})

    frontier.sort(key=lambda row: (row["minimum_shift"], -row["contribution"]))
    best = current["contribution"] if current else float("-inf")
    improving = []
    for row in frontier:
        if row["contribution"] > best:
            improving.append(row)
            best = row["contribution"]
    return {"original_terms_choice": current, "proposed_terms_choice": shifted,
            "proposed_shift_status": proposed["status"],
            "funded_choice": shifted if proposed["status"] == "committed" else current,
            "improving_shift_thresholds": improving}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    arguments = parser.parse_args()
    case = json.loads(arguments.case.read_text(encoding="utf-8"))
    print(json.dumps(analyze(case), indent=2))
