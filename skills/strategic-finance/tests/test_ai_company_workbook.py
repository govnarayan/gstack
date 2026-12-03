import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_ai_company_model import reconcile, sheets_from_export


class AICompanyWorkbookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workbook = ROOT / "examples" / "ai-company-model.xlsx"

    def test_exported_workbook_balances_and_flows_reconcile(self):
        self.assertGreaterEqual(reconcile(*sheets_from_export(self.workbook)), 242)

    def test_checker_rejects_a_corrupted_cash_balance(self):
        sheets, formulas = sheets_from_export(self.workbook)
        sheets["Balance Sheet"]["B6"] += 1
        with self.assertRaisesRegex(ValueError, "cash roll-forward"):
            reconcile(sheets, formulas)

    def test_checker_rejects_a_corrupted_annual_deferral(self):
        sheets, formulas = sheets_from_export(self.workbook)
        sheets["Working Capital"]["B12"] += 1
        with self.assertRaisesRegex(ValueError, "deferred revenue movement"):
            reconcile(sheets, formulas)


if __name__ == "__main__":
    unittest.main()
