import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from dated_liquidity import analyze


class DatedLiquidityTests(unittest.TestCase):
    def setUp(self):
        path = ROOT / "assets" / "ai-application-example" / "dated-liquidity-case.json"
        self.case = json.loads(path.read_text(encoding="utf-8"))

    def test_restricted_cash_is_separate_and_disputed_receipt_is_excluded(self):
        current = analyze(self.case)["current"]
        self.assertEqual(current["closing_total_cash"], 1165000)
        self.assertEqual(current["closing_unrestricted"], 870000)
        self.assertEqual(current["closing_restricted"], 295000)
        self.assertEqual(current["excluded_conditional_events"], ["disputed-receipt"])

    def test_first_breach_is_separate_from_later_positive_cash(self):
        current = analyze(self.case)["current"]
        self.assertEqual(current["first_breach"]["date"], "2027-05-06")
        self.assertEqual(current["support_through_horizon"], 70000)

    def test_unapproved_date_deferral_moves_breach_but_does_not_clear_it(self):
        delayed = analyze(self.case)["deferred_collateral"]
        self.assertEqual(delayed["first_breach"]["date"], "2027-05-28")
        self.assertEqual(delayed["support_through_horizon"], 30000)
        self.assertFalse(delayed["clears_committed_floor"])

    def test_uncertain_same_day_order_assumes_outflow_first(self):
        self.case["events"][2]["date"] = "2027-05-06"
        current = analyze(self.case)["current"]
        self.assertEqual(current["first_breach"]["id"], "supplier-collateral")

    def test_no_unexplained_restricted_release(self):
        self.case["events"][2]["restricted"] = -400000
        with self.assertRaisesRegex(ValueError, "Restricted cash overdraw"):
            analyze(self.case)

    def test_verified_intraday_order_can_remove_a_stress_breach(self):
        self.case["events"][1]["settlement_order"] = 2
        self.case["events"][2].update(date="2027-05-06", settlement_order=1)
        self.assertEqual(analyze(self.case)["current"]["first_breach"]["date"], "2027-05-28")


if __name__ == "__main__":
    unittest.main()
