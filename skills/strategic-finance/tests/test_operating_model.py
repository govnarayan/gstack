import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from operating_model import Opening, analyze, snapshot_hash


def read_case(name):
    return json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8"))


class OperatingModelTests(unittest.TestCase):
    def setUp(self):
        self.case = read_case("acquisition")

    def test_actuals_reconcile_and_deployment_is_the_revenue_miss(self):
        result = analyze(self.case)
        closed = result["last_closed_period"]["current_forecast"]
        self.assertEqual((closed["bookings"], closed["deployed"], closed["revenue"]),
                         (5, 1, 24000))
        self.assertEqual(result["revenue_bridges_to_current"]["approved_budget"],
                         {"demand": 0, "deployment_capacity": -32000, "usage_and_price": 0})

    def test_contribution_does_not_pay_a_bill_before_collection(self):
        result = analyze(self.case)["actions"]["temporary_delivery"]
        self.assertEqual(result["incremental_contribution"], 26000)
        self.assertEqual(result["summary"]["cash_low_period"], "2027-05")
        self.assertEqual(result["funding_gap"], 7300)
        self.assertFalse(result["eligible_for_approval"])

    def test_standalone_action_can_be_staged_but_unconfirmed_offer_cannot(self):
        actions = analyze(read_case("standalone"))["actions"]
        self.assertTrue(actions["stage_capacity"]["eligible_for_approval"])
        self.assertEqual(actions["stage_capacity"]["incremental_contribution"], 8000)
        self.assertEqual(actions["prepay_capacity"]["funding_gap"], 25000)
        partner = actions["unconfirmed_partner_capacity"]
        self.assertFalse(partner["eligible_for_approval"])
        self.assertEqual(partner["reasons"], ["Operating evidence is unconfirmed"])

    def test_frozen_deal_and_budget_cannot_be_silently_rewritten(self):
        for field in ("approved_deal", "approved_budget"):
            with self.subTest(version=field):
                case = copy.deepcopy(self.case)
                case["versions"][field][0]["slots"] -= 1
                with self.assertRaisesRegex(ValueError, "frozen snapshot"):
                    analyze(case)

    def test_action_cannot_rewrite_closed_actuals(self):
        self.case["actions"]["temporary_delivery"]["rows"][0]["slots"] += 1
        with self.assertRaisesRegex(ValueError, "rewrites actuals"):
            analyze(self.case)

    def test_mismatched_observed_cash_fails(self):
        self.case["observed_financials"][0]["cash"] -= 1
        with self.assertRaisesRegex(ValueError, "closed financials do not reconcile"):
            analyze(self.case)

    def test_bookings_cannot_exceed_eligible_opportunities(self):
        self.case["versions"]["current_forecast"][1]["bookings"] = 9
        with self.assertRaisesRegex(ValueError, "bookings exceed"):
            analyze(self.case)

    def test_missing_month_cannot_silently_shortcut_cash_collection(self):
        case = read_case("standalone")
        case["versions"]["current_forecast"].pop(1)
        with self.assertRaisesRegex(ValueError, "consecutive calendar months"):
            analyze(case)

    def test_zero_revenue_has_undefined_gross_margin(self):
        case = read_case("standalone")
        case["versions"]["current_forecast"][0]["usage_per_live"] = 0
        result = analyze(case)
        current = result["monthly"]["current_forecast"]
        self.assertIsNone(current[0]["gross_margin_pct"])
        self.assertEqual(current[1]["collections"], 0)

    def test_funding_gap_changes_with_cash_floor(self):
        self.case["cash_floor"] = 77700
        action = analyze(self.case)["actions"]["temporary_delivery"]
        self.assertEqual(action["funding_gap"], 0)
        self.assertTrue(action["eligible_for_approval"])

    def test_approval_uses_cash_from_the_decision_date(self):
        self.case["opening"] = {"cash": 72000, "receivables": 83000, "live": 5, "backlog": 0}
        opening = Opening(**self.case["opening"])
        for version in ("approved_deal", "approved_budget"):
            self.case[f"{version}_hash"] = snapshot_hash(opening, self.case["versions"][version])
        self.case["observed_financials"][0]["collections"] = 83000
        self.case["cash_floor"] = 75000
        action = analyze(self.case)["actions"]["temporary_delivery"]
        self.assertEqual(action["summary"]["cash_low"], 72000)
        self.assertEqual(action["cash_low_from_cutoff"], 77700)
        self.assertTrue(action["eligible_for_approval"])

    def test_bridge_groups_changes_when_intermediate_state_is_infeasible(self):
        case = read_case("standalone")
        current = case["versions"]["current_forecast"]
        current[0]["slots"] = 4
        current[1]["churn"] = 8
        result = analyze(case)
        bridge = result["revenue_bridges_to_current"]["approved_budget"]
        self.assertIn("demand_and_deployment_capacity", bridge)
        versions = result["versions"]
        self.assertEqual(sum(bridge.values()),
                         versions["current_forecast"]["revenue"] - versions["approved_budget"]["revenue"])


if __name__ == "__main__":
    unittest.main()
