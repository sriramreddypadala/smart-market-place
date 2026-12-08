"""Run all 36 sessions' benchmarks & tests sequentially."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SCRIPTS = [
    ("Session 01 Tests", ROOT / "CO1/Session1/test_session1.py"),
    ("Session 01", ROOT / "CO1/Session1/experiment.py"),
    ("Session 02", ROOT / "CO1/Session2/experiment.py"),
    ("Session 03", ROOT / "CO1/Session3/experiment.py"),
    ("Session 04", ROOT / "CO1/Session4/experiment.py"),
    ("Session 05", ROOT / "CO1/Session5/experiment.py"),
    ("Session 06 (M1)", ROOT / "CO1/Session6/milestone_m1.py"),
    ("Session 07", ROOT / "CO2/Session7/experiment.py"),
    ("Session 08", ROOT / "CO2/Session8/experiment.py"),
    ("Session 09", ROOT / "CO2/Session9/experiment.py"),
    ("Session 10", ROOT / "CO2/Session10/experiment.py"),
    ("Session 11", ROOT / "CO2/Session11/experiment.py"),
    ("Session 12 (M2)", ROOT / "CO2/Session12/experiment.py"),
    ("Session 13", ROOT / "CO3/Session13/experiment.py"),
    ("Session 14", ROOT / "CO3/Session14/experiment.py"),
    ("Session 15", ROOT / "CO3/Session15/experiment.py"),
    ("Session 16", ROOT / "CO3/Session16/experiment.py"),
    ("Session 17", ROOT / "CO3/Session17/experiment.py"),
    ("Session 18 (M3)", ROOT / "CO3/Session18/milestone_m3.py"),
    ("Session 19", ROOT / "CO4/Session19/experiment.py"),
    ("Session 20", ROOT / "CO4/Session20/experiment.py"),
    ("Session 21", ROOT / "CO4/Session21/experiment.py"),
    ("Session 22", ROOT / "CO4/Session22/experiment.py"),
    ("Session 23", ROOT / "CO4/Session23/experiment.py"),
    ("Session 24 (M4)", ROOT / "CO4/Session24/milestone_m4.py"),
    ("Session 25", ROOT / "CO5/Session25/experiment.py"),
    ("Session 26", ROOT / "CO5/Session26/experiment.py"),
    ("Session 27", ROOT / "CO5/Session27/experiment.py"),
    ("Session 28", ROOT / "CO5/Session28/experiment.py"),
    ("Session 29", ROOT / "CO5/Session29/experiment.py"),
    ("Session 30 (M5)", ROOT / "CO5/Session30/milestone_m5.py"),
    ("Session 31", ROOT / "CO6/Session31/experiment.py"),
    ("Session 32", ROOT / "CO6/Session32/experiment.py"),
    ("Session 33", ROOT / "CO6/Session33/experiment.py"),
    ("Session 34", ROOT / "CO6/Session34/experiment.py"),
    ("Session 35", ROOT / "CO6/Session35/experiment.py"),
    ("Session 36 (M6)", ROOT / "CO6/Session36/milestone_m6.py"),
]


def main():
    failed = []
    for label, script in SCRIPTS:
        print(f"=== Running {label} ({script.name}) ===")
        res = subprocess.run([sys.executable, str(script)], cwd=str(script.parent), capture_output=True, text=True)
        if res.returncode != 0:
            print(f"FAIL: {label}\n{res.stderr}")
            failed.append(label)
        else:
            last_lines = "\n".join(res.stdout.strip().splitlines()[-4:])
            print(last_lines)
    print("\n" + "=" * 50)
    if failed:
        print(f"FAILED ({len(failed)}): {failed}")
        sys.exit(1)
    else:
        print(f"ALL {len(SCRIPTS)} SCRIPTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
