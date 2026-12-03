"""Compare serving routes against the incumbent's monthly minimum-spend kink."""
import argparse
import json
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path


def integer_neighbors(value):
    return (int(value.to_integral_value(rounding=ROUND_FLOOR)),
            int(value.to_integral_value(rounding=ROUND_CEILING)))


def analyze(case):
    total, cap, proposed = (case[key] for key in ("monthly_workloads", "eligible_cap", "proposed"))
    if any(type(value) is not int for value in (total, cap, proposed)) or not 0 <= proposed <= cap <= total:
        raise ValueError("Require integer workloads with 0 <= proposed <= eligible cap <= total")
    fields = ("incumbent_rate", "incumbent_minimum", "alternative_rate", "routing_overhead_rate", "dual_running_cost")
    rate, minimum, alternative, overhead, fixed = (Decimal(case[key]) for key in fields)
    if any(not value.is_finite() or value < 0 for value in (rate, minimum, alternative, overhead, fixed)):
        raise ValueError("Rates and commitments must be nonnegative and finite")
    variable = alternative + overhead
    baseline = max(minimum, rate * total)

    def cost(moved):
        return max(minimum, (total - moved) * rate) + moved * variable + (fixed if moved else 0)

    kink = (rate * total - minimum) / rate if rate else Decimal(0)
    # Each active segment is linear. Check both integer sides of its kink and the endpoints.
    candidates = {0, cap}
    if cap:
        candidates.add(1)
        candidates.update(n for n in integer_neighbors(kink) if 1 <= n <= cap)
    best = min(candidates, key=lambda moved: (cost(moved), moved))
    segments = [
        (Decimal(0), min(kink, cap), rate * total + fixed, variable - rate),
        (max(Decimal(0), kink), Decimal(cap), minimum + fixed, variable),
    ]
    break_even = set()
    tie_intervals = []
    for low, high, intercept, slope in segments:
        if slope:
            root = (baseline - intercept) / slope
            if 0 < root and low <= root <= high:
                break_even.add(root)
        elif intercept == baseline:
            lower = max(1, integer_neighbors(low)[1])
            upper = integer_neighbors(high)[0]
            if lower <= upper:
                tie_intervals.append({"first_workload": lower, "last_workload": upper})

    return {
        "baseline_cost": str(baseline), "proposed_workloads": proposed, "proposed_cost": str(cost(proposed)),
        "best_workloads": best, "best_cost": str(cost(best)), "best_monthly_savings": str(baseline - cost(best)),
        "remaining_incumbent_workloads": total - best,
        "proposed_unused_incumbent_commitment": str(max(Decimal(0), minimum - (total - proposed) * rate)),
        "commitment_kink_workloads": str(kink) if 0 < kink <= cap else None,
        "positive_volume_break_even_points": [format(point, "f") for point in sorted(break_even)],
        "whole_workload_tie_intervals": tie_intervals,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    arguments = parser.parse_args()
    case = json.loads(arguments.case.read_text(encoding="utf-8"))
    print(json.dumps(analyze(case), indent=2))
