import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from portfolio_allocation import analyze


class PortfolioAllocationTests(unittest.TestCase):
    def setUp(self):
        path = ROOT / "assets" / "ai-application-example" / "portfolio-allocation-case.json"
        self.case = json.loads(path.read_text(encoding="utf-8"))

    def test_smallest_shift_and_best_proposed_shift_choose_different_portfolios(self):
        result = analyze(self.case)
        self.assertEqual(result["funded_choice"]["options"], ["enterprise_deployment", "churn_rescue"])
        self.assertEqual(result["proposed_terms_choice"]["options"], ["cloud_commitment", "parent_channel"])
        thresholds = [(choice["minimum_shift"], choice["contribution"])
                      for choice in result["improving_shift_thresholds"]]
        self.assertEqual(thresholds, [(10000, 415000), (40000, 420000), (130000, 490000)])

    def test_confirmed_shift_can_be_used_for_funded_portfolio(self):
        self.case["payment_shift"]["status"] = "committed"
        self.assertEqual(analyze(self.case)["funded_choice"]["contribution"], 420000)

    def test_payment_shift_cannot_fix_a_later_cash_breach(self):
        self.case["windows"][1]["base_cash"] -= 200000
        result = analyze(self.case)
        for choice in result["improving_shift_thresholds"]:
            self.assertTrue(all(row["closing_cash"] >= 950000 for row in choice["windows"]))
        self.assertEqual(result["funded_choice"]["contribution"], 385000)

    def test_staffing_gates_cannot_be_funded_away(self):
        self.case["windows"][0]["slots"] = 1
        result = analyze(self.case)
        self.assertLessEqual(result["proposed_terms_choice"]["contribution"], 260000)

    def test_existing_bundle_wins_equal_contribution_after_payment_shift(self):
        cloud = self.case["options"].pop(1)
        cloud["incremental_contribution"] = 230000
        self.case["options"].insert(0, cloud)
        self.case["payment_shift"].update(proposed_amount=10000, status="committed")
        result = analyze(self.case)
        self.assertEqual(result["funded_choice"], result["original_terms_choice"])
        self.assertEqual(result["improving_shift_thresholds"][0]["minimum_shift"], 40000)


if __name__ == "__main__":
    unittest.main()
