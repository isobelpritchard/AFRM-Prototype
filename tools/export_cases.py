"""Export the 'Test cases' sheet of AFRM_test_cases.xlsx to tools/cases.csv.

Needs openpyxl (a development-only dependency; the AFRM program itself uses
only the standard library). Usage:
    python tools/export_cases.py docs/AFRM_test_cases.xlsx tools/cases.csv
"""
import csv
import sys

import openpyxl


def main(xlsx_path: str, csv_path: str) -> None:
    ws = openpyxl.load_workbook(xlsx_path, data_only=True)["Test cases"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tc_id", "requirement", "technique", "level", "inputs", "expected", "notes"])
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            tc, _obj, req, _risk, tech, level, inputs, expected = row[:8]
            notes = row[12] or ""
            w.writerow([tc, req, tech, level, inputs, expected, notes])
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
