import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from commitment_routing import analyze


class CommitmentRoutingTests(unittest.TestCase):
    def setUp(self):
        path = ROOT / "assets" / "ai-application-example" / "commitment-routing-case.json"
        self.case = json.loads(path.read_text(encoding="utf-8"))

    def test_price_kink_makes_partial_migration_best(self):
        result = analyze(self.case)
        self.assertEqual(result["best_workloads"], 400000)
        self.assertEqual(Decimal(result["best_monthly_savings"]), 3000)
        self.assertEqual(Decimal(result["proposed_cost"]), 118000)
        self.assertEqual([Decimal(x) for x in result["positive_volume_break_even_points"]],
                         [250000, 450000])

    def test_lower_quality_cap_can_erase_economics(self):
        self.case.update(eligible_cap=240000, proposed=240000)
        self.assertEqual(analyze(self.case)["best_workloads"], 0)

    def test_floor_can_be_binding_from_first_workload(self):
        self.case["incumbent_minimum"] = "120000"
        self.assertEqual(analyze(self.case)["best_workloads"], 0)

    def test_eligibility_caps_the_unconstrained_economic_optimum(self):
        self.case.update(eligible_cap=350000, proposed=350000)
        result = analyze(self.case)
        self.assertEqual(result["best_workloads"], 350000)
        self.assertEqual(Decimal(result["best_monthly_savings"]), 2000)

    def test_total_without_a_commitment_can_use_full_eligible_cap(self):
        self.case["incumbent_minimum"] = "0"
        self.assertEqual(analyze(self.case)["best_workloads"], 550000)

    def test_flat_break_even_interval_is_explicit(self):
        self.case.update(alternative_rate="0.065", dual_running_cost="0")
        result = analyze(self.case)
        self.assertEqual(result["best_workloads"], 0)
        self.assertEqual(result["whole_workload_tie_intervals"],
                         [{"first_workload": 1, "last_workload": 400000}])


if __name__ == "__main__":
    unittest.main()
