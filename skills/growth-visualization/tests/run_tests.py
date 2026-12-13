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
        if p.returncode == 0 and " intact" not in p.stdout:
            problems.append("script not stamped: run `python3 assets/quick_chart.py --stamp` after editing it")
        if problems:
            failed += 1
            print(f"FAIL   {name}: " + "; ".join(problems))
        else:
            print(f"PASS   {name}")
    pack = os.path.join(HERE, "..", "gemini", "growth-viz-gemini.zip")
    if os.path.exists(pack):
        import zipfile
        root = os.path.join(HERE, "..")
        src = {"quick_chart.py.txt": SCRIPT, "SKILL.md": os.path.join(root, "SKILL.md"),
               "quick-chart.md": os.path.join(root, "references", "quick-chart.md"),
               "chart-guide.md": os.path.join(root, "references", "chart-guide.md"),
               "gem-instructions.md": os.path.join(root, "gemini", "gem-instructions.md")}
        with zipfile.ZipFile(pack) as z:
            stale = [n for n, f in src.items() if z.read(n) != open(f, "rb").read()]
        skill_zip = os.path.join(root, "gemini", "growth-visualization-skill.zip")
        with zipfile.ZipFile(skill_zip) as z:
            names = set(z.namelist())
            for n, f in {"SKILL.md": os.path.join(root, "SKILL.md"), "assets/quick_chart.py.txt": SCRIPT}.items():
                if n not in names or z.read(n) != open(f, "rb").read():
                    stale.append("skill zip " + n)
        fresh = not stale
        print(("PASS   " if fresh else "FAIL   ") + "gemini pack" +
              ("" if fresh else f": {', '.join(stale)} changed since the pack was built; run gemini/make_pack.sh"))
        failed += 0 if fresh else 1
        cases.append(pack)
    print(f"\n{len(cases) - failed}/{len(cases)} passed" + (f"; PNGs in {out_dir}" if keep else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
