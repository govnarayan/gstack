"""Independently reconcile an exported AI company workbook using its cached cells."""
import argparse
import math
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def sheets_from_export(path):
    with ZipFile(path) as archive:
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        relationships = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in relationships}
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            tree = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in row.iter(MAIN + "t")) for row in tree]
        sheets = {}
        formulas = {}
        for sheet in workbook.find(MAIN + "sheets"):
            target = targets[sheet.attrib[REL + "id"]]
            target = target.lstrip("/") if target.startswith("/") else "xl/" + target
            document = ElementTree.fromstring(archive.read(target))
            name = sheet.attrib["name"]
            cells = sheets[name] = {}
            formulas[name] = 0
            for cell in document.iter(MAIN + "c"):
                ref = cell.attrib["r"]
                if cell.find(MAIN + "f") is not None:
                    formulas[name] += 1
                raw = cell.findtext(MAIN + "v")
                kind = cell.attrib.get("t", "n")
                if kind == "e":
                    raise ValueError(f"{name}!{ref}: Excel error {raw}")
                if kind == "inlineStr":
                    cells[ref] = "".join(t.text or "" for t in cell.iter(MAIN + "t"))
                elif raw is not None:
                    cells[ref] = shared[int(raw)] if kind == "s" else float(raw) if kind == "n" else raw
        return sheets, formulas


def row_lookup(cells):
    return {
        value: int(address[1:])
        for address, value in cells.items()
        if address.startswith("A") and address[1:].isdigit() and isinstance(value, str)
    }


def reconcile(sheets, formulas):
    rows = {name: row_lookup(cells) for name, cells in sheets.items()}
    checked = 0
    deployed_equipment = 0

    def get(sheet, row, c):
        return sheets[sheet][f"{c}{rows[sheet][row]}"]

    def check(label, measured, expected):
        nonlocal checked
        if not math.isclose(measured, expected, rel_tol=1e-10, abs_tol=1e-7):
            raise ValueError(f"{label}: {measured} differs from {expected}")
        checked += 1

    for code in range(ord("B"), ord("Y") + 1):
        c = chr(code)
        def balance(row):
            return get("Balance Sheet", row, c)

        def flow(row):
            return get("Cash Flow", row, c)

        def capital(row):
            return get("Working Capital", row, c)

        def serving(row):
            return get("AI Serving", row, c)

        def assets(row):
            return get("Assets and Funding", row, c)

        def sales(row):
            return get("Revenue", row, c)

        check(c + " balance identity", balance("Total assets"),
              balance("Total liabilities") + balance("Closing stockholders equity"))
        check(c + " cash roll-forward", balance("Cash and equivalents"),
              flow("Opening cash") + flow("Cash flow after capex") +
              flow("Net debt proceeds") + flow("Equity proceeds assumption"))
        check(c + " operating cash via independent direct proof",
              flow("Cash flow from operations"),
              get("Checks", "Direct cash receipts less payments", c))
        check(c + " deferred revenue movement", balance("Deferred platform revenue"),
              capital("Opening deferred revenue") + capital("Annual platform invoices") -
              capital("Platform revenue recognized"))
        check(c + " prepayment movement", balance("Prepaid cloud and API credits"),
              serving("Opening API credits") + serving("API credits prepaid in cash") -
              serving("Credits applied to API use") - serving("Credits expired and expensed"))
        check(c + " deferred commissions", balance("Deferred contract acquisition costs"),
              capital("Opening deferred commissions") + capital("Capitalized incremental commissions") -
              capital("Commission amortization"))
        check(c + " in-service equipment", balance("Net PP&E in service"),
              assets("Opening net PP&E excluding CIP") + assets("Other capex cash") +
              assets("Placed in service from CIP") - assets("Other depreciation") -
              assets("Serving depreciation"))
        check(c + " bookings to staffed deployment", sales("New live deployments"),
              min(sales("Deployment slots available"),
                  sales("Opening deployment backlog") + sales("New attached bookings")))
        check(c + " deployed routing", serving("API serving attempts incl. overflow"),
              serving("Serving attempts incl. fallbacks (000s)") -
              min(serving("Attempts requested on owned compute"),
                  serving("Owned compute usable capacity (000s)")))
        deployed_equipment += assets("Placed in service from CIP")
        if deployed_equipment <= 0:
            check(c + " capacity before commissioning",
                  serving("Owned compute usable capacity (000s)"), 0)
            check(c + " depreciation before commissioning", assets("Serving depreciation"), 0)
        check(c + " modeled control exceptions", get("Checks", "Balance and schedule exceptions", c), 0)
    summary = sheets["Overview"]
    check("summary revenue", summary["D7"], sum(
        get("Income Statement", "Total revenue", chr(code)) for code in range(ord("B"), ord("Y") + 1)
    ))
    check("summary exception count", summary["D16"], 0)
    if any(formulas[sheet] < 24 for sheet in ("Income Statement", "Balance Sheet", "Cash Flow")):
        raise ValueError("Statement formulas missing")
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbooks", type=Path, nargs="+")
    for path in parser.parse_args().workbooks:
        checked = reconcile(*sheets_from_export(path))
        print(f"{path.name}: {checked} exported-value checks passed")


if __name__ == "__main__":
    main()
