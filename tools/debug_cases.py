"""Small entry point for stepping through the two key findings in a debugger.

In VS Code, open this file, set breakpoints in src/status.py (line 16) and
src/calculations.py (line 24), and run "Python: Current File" with an
argument:  nan   or   float

    nan    F-01: a NaN endpoint falls through assess_status to "Meets"
    float  F-02: TC6.10 endpoint that equals the threshold on paper

Usage:  python tools/debug_cases.py nan [--repo <path to checkout>]
"""
import argparse
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("case", choices=["nan", "float"])
ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
args = ap.parse_args()
sys.path.insert(0, str(Path(args.repo) / "src"))

import calculations as calc  # noqa: E402
from models import FlightInputs  # noqa: E402
from status import assess_status  # noqa: E402

if args.case == "nan":
    inputs = FlightInputs(float("nan"), 200, 250, 500, 80, 100, 200)
else:
    inputs = FlightInputs(205.0, 61.1, 52.0, 157.2, 0, 0, 20.29)

endpoint = calc.endpoint_fuel_kg(inputs)
print("endpoint =", repr(endpoint), "| threshold =", repr(inputs.reserve_threshold_kg))
print("status   =", assess_status(inputs))
