"""build_and_validate.py - Task 01 "Specify logic"

Reads the ORIGINAL practice data (never modified), checks each record against
the documented input constraints, builds the truth table with a derived output
column, runs a cycle-based reference model of the controller, and records the
three validation cases.

Run from the project root:
    python3 scripts/build_and_validate.py

Outputs:
    work/truth_table.csv          16-row truth table + derived_output + match
    results/model_log.txt         full log of every check (evidence)
    results/validation.csv        filled-in validation template
"""

import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "input", "practice-data.csv")
TT_OUT = os.path.join(ROOT, "work", "truth_table.csv")
LOG_OUT = os.path.join(ROOT, "results", "model_log.txt")
VAL_OUT = os.path.join(ROOT, "results", "validation.csv")

BIT_FIELDS = ["reset", "enable", "input_a", "input_b"]
FIELDS = ["case_id"] + BIT_FIELDS + ["expected_output"]

log_lines = []


def log(msg):
    print(msg)
    log_lines.append(msg)


# ---------------------------------------------------------------- constraints
def check_record(rec):
    """Return a list of constraint violations for one record (empty = valid).
    Constraint C1: every documented field is present and non-empty.
    Constraint C2: reset/enable/input_a/input_b/expected_output are 0 or 1.
    Missing values are reported, never filled in silently."""
    errors = []
    for f in FIELDS:
        if f not in rec or rec[f] is None or str(rec[f]).strip() == "":
            errors.append(f"C1 missing value in '{f}'")
    for f in BIT_FIELDS + ["expected_output"]:
        v = str(rec.get(f, "")).strip()
        if v != "" and v not in ("0", "1"):
            errors.append(f"C2 '{f}'={v!r} is not binary (0/1)")
    return errors


# ------------------------------------------------------------ logic / model
def comb_logic(reset, enable, a, b):
    """Next-state function: y_next = ~reset & enable & a & b"""
    return int((not reset) and enable and a and b)


class ControllerModel:
    """Cycle-based model of rtl/controller.v
    (synchronous active-high reset, rising-edge register)."""

    def __init__(self):
        self.y = None  # undefined until first reset (power-up assumption)

    def clock(self, reset, enable, a, b):
        self.y = comb_logic(reset, enable, a, b)
        return self.y


def run_case(model, rec):
    """Validate the record, then clock the model once. Returns (status, observed)."""
    errors = check_record(rec)
    if errors:
        return "REJECTED: " + "; ".join(errors), None
    bits = [int(rec[f]) for f in BIT_FIELDS]
    return "OK", model.clock(*bits)


# ------------------------------------------------------------------- main
def main():
    log("Task 01 - Specify logic - reference model log")
    log("Equation : y = ~reset & enable & input_a & input_b   (sum of minterms m7)")
    log("Clocking : rising edge, synchronous active-high reset, reset has priority")
    log(f"Source   : input/practice-data.csv (original, read-only)")
    log("")

    with open(SRC, newline="") as fh:
        rows = list(csv.DictReader(fh))
    log(f"Loaded {len(rows)} records, fields = {list(rows[0].keys())}")

    model = ControllerModel()
    model.clock(1, 0, 0, 0)  # power-up reset cycle
    log(f"INIT     reset applied, y={model.y}")
    log("")
    log("---- Part 1: truth table check ----")

    tt_rows, mismatches = [], 0
    for rec in rows:
        status, observed = run_case(model, rec)
        if status != "OK":
            log(f"{rec['case_id']}  {status}")
            mismatches += 1
            continue
        exp = int(rec["expected_output"])
        match = "Y" if observed == exp else "N"
        mismatches += match == "N"
        log(f"{rec['case_id']}  reset={rec['reset']} enable={rec['enable']} "
            f"a={rec['input_a']} b={rec['input_b']}  expected={exp} "
            f"observed={observed}  {'PASS' if match == 'Y' else 'FAIL'}")
        out = dict(rec)
        out["derived_output"] = observed
        out["match"] = match
        tt_rows.append(out)

    log(f"Truth table: {len(rows) - mismatches}/{len(rows)} rows match the equation")
    log("")

    with open(TT_OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + ["derived_output", "match"])
        w.writeheader()
        w.writerows(tt_rows)

    # ------------------------------------------------ validation cases
    log("---- Part 2: validation cases ----")
    cases = [
        # (id, description, record, expected_text, expected_check)
        ("T01", "Normal input: reset=0 enable=1 a=1 b=1 (practice row T08)",
         {"case_id": "V01", "reset": "0", "enable": "1",
          "input_a": "1", "input_b": "1", "expected_output": "1"},
         "Accepted; y=1 after one clock", lambda s, o: s == "OK" and o == 1),
        ("T02", "Missing or empty input: input_b left blank",
         {"case_id": "V02", "reset": "0", "enable": "1",
          "input_a": "1", "input_b": "", "expected_output": "1"},
         "Rejected with C1 missing-value error; not filled in; model not clocked",
         lambda s, o: s.startswith("REJECTED") and "C1" in s and o is None),
        ("T03", "Constraint violation: input_a=2 (non-binary)",
         {"case_id": "V03", "reset": "0", "enable": "1",
          "input_a": "2", "input_b": "1", "expected_output": "0"},
         "Rejected with C2 not-binary error; model not clocked",
         lambda s, o: s.startswith("REJECTED") and "C2" in s and o is None),
    ]

    val_rows = []
    for tid, desc, rec, exp_text, ok in cases:
        y_before = model.y
        status, observed = run_case(model, rec)
        passed = ok(status, observed)
        obs_text = (f"Accepted; y={observed}" if status == "OK"
                    else f"{status}; y unchanged ({y_before})")
        log(f"{tid}  {desc}")
        log(f"     input    : {rec}")
        log(f"     expected : {exp_text}")
        log(f"     observed : {obs_text}")
        log(f"     result   : {'PASS' if passed else 'FAIL'}")
        val_rows.append({
            "test_id": tid, "test_case": desc, "expected": exp_text,
            "observed": obs_text, "pass_fail": "PASS" if passed else "FAIL",
            "evidence": f"results/model_log.txt ({tid}); "
                        f"Verilog: results/sim_log.txt (V0{tid[-1]})",
        })

    with open(VAL_OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["test_id", "test_case", "expected",
                                           "observed", "pass_fail", "evidence"])
        w.writeheader()
        w.writerows(val_rows)

    n_pass = sum(r["pass_fail"] == "PASS" for r in val_rows)
    log("")
    log(f"Summary: truth table {len(rows) - mismatches}/{len(rows)} match; "
        f"validation {n_pass}/{len(val_rows)} PASS")

    with open(LOG_OUT, "w") as fh:
        fh.write("\n".join(log_lines) + "\n")

    return 0 if mismatches == 0 and n_pass == len(val_rows) else 1


if __name__ == "__main__":
    sys.exit(main())
