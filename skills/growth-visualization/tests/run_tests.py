#!/usr/bin/env python3
"""Rerun the saved quick-chart cases. Each case in tests/cases/ draws a chart and must give the
expected exit code and warnings (and no other warnings). Exit 0 if every case passes.

    python3 skills/growth-visualization/tests/run_tests.py [--keep DIR]

--keep DIR saves the PNGs there so you can look at them. These test the renderer's checks, not the
model's choice of chart: those are the prompt cases in tests/prompts.md.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "assets", "quick_chart.py")


def main():
    keep = sys.argv[sys.argv.index("--keep") + 1] if "--keep" in sys.argv else None
    out_dir = keep or tempfile.mkdtemp()
    os.makedirs(out_dir, exist_ok=True)
    failed = 0
    cases = sorted(glob.glob(os.path.join(HERE, "cases", "*.json")))
    for path in cases:
        name = os.path.splitext(os.path.basename(path))[0]
        case = json.load(open(path, encoding="utf-8"))
        exp = case["expect"]
        png = os.path.join(out_dir, name + ".png")
        p = subprocess.run([sys.executable, SCRIPT, "-", png], input=json.dumps(case["spec"]),
                           capture_output=True, text=True)
        if p.returncode == 4:
            print(f"UNABLE {name}: matplotlib missing")
            failed += 1
            continue
        warns = [ln[5:] for ln in p.stdout.splitlines() if ln.startswith("WARN ")]
        problems = []
        if p.returncode != exp["exit"]:
            problems.append(f"exit {p.returncode}, expected {exp['exit']}: {p.stdout.strip()} {p.stderr.strip()[-300:]}")
        for w in exp["warns"]:
            if not any(w in got for got in warns):
                problems.append(f"missing warning containing '{w}'")
        if len(warns) > len(exp["warns"]):
            problems.append(f"unexpected warnings: {warns}")
        if exp["exit"] == 0 and p.returncode == 0 and not os.path.getsize(png):
            problems.append("empty PNG")
        if problems:
            failed += 1
            print(f"FAIL   {name}: " + "; ".join(problems))
        else:
            print(f"PASS   {name}")
    print(f"\n{len(cases) - failed}/{len(cases)} passed" + (f"; PNGs in {out_dir}" if keep else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
