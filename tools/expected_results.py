"""Independent derivation of the expected results, using exact decimal arithmetic.

This script never runs the AFRM program. It recomputes every numeric expected
value from the case inputs with Python's decimal module and compares it with
the expected-result text in tools/cases.csv. A mismatch means the expected
result in the spreadsheet is wrong (or the derivation is), and is investigated
before the cases are frozen.

Usage:  python tools/expected_results.py [tools/cases.csv]
"""
import csv
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, getcontext
from pathlib import Path

getcontext().prec = 60
STATUS = {"ins": "Insufficient fuel to reach endpoint under the model",
          "below": "Below simulated threshold", "meets": "Meets simulated criteria"}


def q(x: Decimal, dp: int, sign: bool = False) -> str:
    v = x.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)
    s = f"{abs(v):.{dp}f}"
    if v < 0:
        return "-" + s
    return ("+" + s) if sign else s


def derive(vals):
    fuel, flow, gs, dist, plan, act, thr = vals
    total = fuel / flow
    to_thr = max(Decimal(0), (fuel - thr) / flow)
    rng = to_thr * gs
    t = dist / gs
    req = t * flow
    end = fuel - req
    margin = end - thr
    diff = act - plan
    status = STATUS["ins"] if end < 0 else (STATUS["below"] if end < thr else STATUS["meets"])
    if diff > 0:
        dtxt = f"{q(diff, 1, True)} kg (more fuel used than planned)"
    elif diff < 0:
        dtxt = f"{q(diff, 1, True)} kg (less fuel used than planned)"
    else:
        dtxt = "0.0 kg (as planned)"
    return {
        "Total endurance": f"{q(total, 2)} h",
        "Endurance to threshold": f"{q(to_thr, 2)} h",
        "Range preserving threshold": f"{q(rng, 1)} km",
        "Time to route endpoint": f"{q(t, 2)} h",
        "Fuel required to endpoint": f"{q(req, 1)} kg",
        "Predicted fuel at endpoint": f"{q(end, 1)} kg",
        "Margin vs threshold": f"{q(margin, 1, True)} kg",
        "Actual - planned": dtxt,
        "STATUS": status,
    }


def main(path):
    checked = mismatches = skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            main_part = re.split(r";\s*then when asked again[^:]*:", row["inputs"])[0]
            toks = [t.strip() for t in main_part.split(",")]
            try:
                vals = [Decimal(t) for t in toks]
                assert len(vals) == 7 and all(v.is_finite() and v >= 0 for v in vals)
                assert vals[1] > 0 and vals[2] > 0
                assert all(v == 0 or Decimal('1e-6') < v < Decimal('1e9') for v in vals)
            except Exception:
                skipped += 1
                continue
            if "(observation)" in row["technique"]:
                skipped += 1
                continue
            exp = derive(vals)
            for seg in re.split(r";\s+", row["expected"]):
                m = re.match(r"^([A-Za-z][^:]*?): (.+?)\.?$", seg.strip())
                if m and m.group(1) in exp:
                    checked += 1
                    if exp[m.group(1)] != m.group(2):
                        mismatches += 1
                        print(f"MISMATCH {row['tc_id']}: spreadsheet '{m.group(1)}: {m.group(2)}' vs derived '{exp[m.group(1)]}'")
    print(f"Checked {checked} expected values, {mismatches} mismatches, {skipped} cases skipped (error, property or observation cases).")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_name("cases.csv"))))
