"""Run the AFRM command-line test cases against any checkout of the project.

Usage (from anywhere):
    python tools/run_cases.py --repo <path to checkout> --label v1.0.0 [--out evidence]

Reads tools/cases.csv (exported from AFRM_test_cases.xlsx), pipes each case's
inputs into <repo>/src/main.py, saves the console output of every case to
<out>/<label>/<TC>.txt, and writes <out>/<label>/results.csv and run_info.txt.

Outcomes: PASS, FAIL, OBSERVED (characterisation cases with no pass/fail) and
MANUAL (cases that need a person or another tool: screenshots, coverage,
performance). The expected results in the CSV were written before the run;
this script never edits them. Standard library only.
"""
import argparse
import csv
import datetime
import platform
import re
import subprocess
import sys
from pathlib import Path

TIMEOUT_S = 20
MANUAL = {
    "TC11.6": "Run: python -m pytest --cov=src --cov-branch --cov-report=term-missing (needs pytest-cov)",
    "TC12.1": "Run: python measure.py (Windows only) and record the figures",
}
UNIT_CASES = {
    "TC11.1": "FlightInputs(float('nan'),200,250,500,80,100,200)",
    "TC11.2": "FlightInputs(float('inf'),200,250,float('inf'),80,100,200)",
}
SECTIONS = {"Inputs", "Endurance and range", "Endpoint fuel", "Fuel use comparison", "STATUS"}


def parse_inputs(text: str):
    """Return (list of lines to type, close_stdin)."""
    if text.strip().lower().startswith("no input"):
        return [], True
    parts = re.split(r";\s*then when asked again[^:]*:\s*", text, maxsplit=1)
    values = [v.strip() for v in parts[0].split(",")]
    if len(parts) > 1:
        values += [v.strip() for v in parts[1].split(",")]
    return ["" if v == "[blank]" else v for v in values], False


def run_cli(repo: Path, lines, close_stdin):
    env = {"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PATH": ""}
    import os
    env = {**os.environ, **env}
    stdin = subprocess.DEVNULL if close_stdin else None
    data = None if close_stdin else ("\n".join(lines) + "\n").encode("utf-8")
    try:
        p = subprocess.run([sys.executable, str(repo / "src" / "main.py")], cwd=repo, input=data,
                           stdin=stdin, capture_output=True, timeout=TIMEOUT_S, env=env)
        out = p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")
        return out, None
    except subprocess.TimeoutExpired:
        return "", f"timeout after {TIMEOUT_S} s (possible endless re-prompt)"


def run_unit(repo: Path, ctor: str):
    code = ("import sys; sys.path.insert(0,'src'); from models import FlightInputs; "
            f"from status import assess_status; print(assess_status({ctor}))")
    p = subprocess.run([sys.executable, "-c", code], cwd=repo, capture_output=True, timeout=TIMEOUT_S)
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def norm(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text)


def line_value(out: str, label: str):
    for ln in norm(out).splitlines():
        ln = ln.strip()
        if ln.startswith(label + ":"):
            return ln[len(label) + 1:].strip()
    return None


def check_segment(seg: str, out: str, n: str):
    """Return (ok, reason) for one expected-result segment."""
    seg = seg.strip().rstrip(".")
    if not seg:
        return True, ""
    if seg.startswith("Every input is echoed"):
        items = seg.split(":", 1)[1].split(",")
        for it in items:
            m = re.match(r"^\s*(.*?) (\d[\d.]*) (kg/h|km/h|kg|km)\s*$", it)
            if m and f"{m.group(1)}: {m.group(2)} {m.group(3)}" not in n:
                return False, f"missing echo '{it.strip()}'"
        return True, ""
    if seg.startswith("Message shown:"):
        msg = seg.split(":", 1)[1].strip().strip('"')
        return (msg in out), f"message not shown: {msg}"
    if seg == "No validation message is shown":
        return ("Invalid inputs" not in out), "a validation message was shown"
    if seg.startswith("No results appear before"):
        first_err, first_res = out.find("Invalid inputs"), out.find("AFRM RESULTS")
        ok = first_err != -1 and first_res != -1 and first_err < first_res
        return ok, "results appeared before the correction, or no message was shown"
    if seg == "results appear once afterwards":
        return (out.count("AFRM RESULTS") == 1), f"results shown {out.count('AFRM RESULTS')} times"
    if seg.startswith("Sections shown:"):
        wanted = [s.strip() for s in seg.split(":", 1)[1].split(",")]
        missing = [s for s in wanted if s not in out]
        return (not missing), f"missing sections {missing}"
    if seg.startswith("The program exits with a message"):
        ok = "Traceback" not in out and out.strip() != ""
        return ok, "traceback shown or no message"
    if seg.startswith("No infinite or NaN"):
        bad = re.findall(r"(?i)(?<![A-Za-z])(-?inf|nan)(?![A-Za-z])", out)
        return (not bad), f"non-finite figure displayed: {bad[:3]}"
    if seg.startswith("assess_status does not return"):
        return ("MEETS_CRITERIA" not in out), "returned Meets simulated criteria"
    m = re.match(r"^([A-Za-z][^:]*?): (.+)$", seg)
    if m:
        return (f"{m.group(1)}: {m.group(2)}" in n), f"expected '{seg}'"
    return True, ""


def check_special(tc: str, out: str):
    """Cases whose expected result is a property, not an exact string."""
    n = norm(out)
    if tc == "TC6.12":
        val = line_value(out, "Predicted fuel at endpoint") or ""
        ok = "STATUS: Insufficient fuel to reach endpoint under the model" in n and not re.match(r"^[+-]?0\.0 kg", val)
        return ok, f"endpoint shown as '{val}' beside the status"
    if tc == "TC10.3":
        val = line_value(out, "Actual - planned") or ""
        ok = "more fuel used than planned" in val and not re.match(r"^\+?0\.0 kg", val)
        return ok, f"difference shown as '{val}'"
    if tc == "TC9.8":
        bad = re.findall(r"(?<![\d.])-0\.0(?!\d)", out)
        return (not bad), "negative zero displayed"
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="path to the checkout under test")
    ap.add_argument("--label", required=True, help="version label, e.g. v1.0.0")
    ap.add_argument("--out", default="evidence", help="evidence folder (default: evidence)")
    ap.add_argument("--cases", default=str(Path(__file__).with_name("cases.csv")))
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    outdir = Path(a.out) / a.label
    outdir.mkdir(parents=True, exist_ok=True)

    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
        tags = subprocess.run(["git", "tag", "--points-at", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.split()
    except OSError:
        commit, tags = "unknown", []
    (outdir / "run_info.txt").write_text(
        f"Run: {datetime.datetime.now().isoformat(timespec='seconds')}\nLabel: {a.label}\nCommit: {commit}\n"
        f"Tags at commit: {', '.join(tags) or 'none'}\nPython: {platform.python_version()}\nPlatform: {platform.platform()}\n"
        f"Cases file: {a.cases}\n", encoding="utf-8")

    results = []
    with open(a.cases, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tc, expected = row["tc_id"], row["expected"]
            if tc in MANUAL:
                results.append((tc, "MANUAL", MANUAL[tc], ""))
                continue
            if tc in UNIT_CASES:
                out, err = run_unit(repo, UNIT_CASES[tc]), None
            else:
                lines, close = parse_inputs(row["inputs"])
                out, err = run_cli(repo, lines, close)
            (outdir / f"{tc}.txt").write_text(out, encoding="utf-8")
            if err:
                results.append((tc, "FAIL", err, f"{tc}.txt"))
                continue
            n = norm(out)
            key = [ln.strip() for ln in n.splitlines() if re.match(r"\s*(Predicted|Margin|Actual -|STATUS|Total endurance|Range|Fuel required|Time to|Endurance to|.*must|.*cannot|.*missing|.*Traceback|.*Error)", ln.strip())]
            actual = " | ".join(key) if key else n.strip().replace("\n", " | ")[:300]
            if "(observation)" in row["technique"]:
                results.append((tc, "OBSERVED", actual, f"{tc}.txt"))
                continue
            special = check_special(tc, out)
            if special:
                ok, why = special
                results.append((tc, "PASS" if ok else "FAIL", actual if ok else f"{why}. {actual}", f"{tc}.txt"))
                continue
            problems = []
            for seg in re.split(r";\s+", expected):
                ok, why = check_segment(seg, out, n)
                if not ok:
                    problems.append(why)
            results.append((tc, "FAIL" if problems else "PASS", ("; ".join(problems) + ". " if problems else "") + actual, f"{tc}.txt"))

    with open(outdir / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tc_id", "result", "actual_result_or_reason", "evidence_file"])
        w.writerows(results)
    counts = {}
    for _tc, r, _a, _e in results:
        counts[r] = counts.get(r, 0) + 1
    print(f"{a.label} @ {commit}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for tc, r, why, _e in results:
        if r in ("FAIL", "OBSERVED", "MANUAL"):
            print(f"  {r:8} {tc:8} {why[:150]}")


if __name__ == "__main__":
    main()
