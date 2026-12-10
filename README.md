# Task 01 - Specify logic (VLSI Design Internship, practice project)

> All data in this repository is **synthetic practice data**. It contains no real client, student or customer records, and no credentials.

## Goal

Specify the logic of a simple digital controller: write the **truth table** and the **clock/reset assumptions**, then validate them.

## Result

```
y = ~reset & enable & input_a & input_b        (Σm(7), registered output)
```

- Reset is synchronous, active-high and has the highest priority.
- Enable is active-high. When it is low, the output is cleared to 0.
- Truth table: **16 / 16** practice rows match the equation.
- Validation: **3 / 3** cases pass (normal, missing input, constraint violation).

## Repository layout

| Path | What it is |
|------|-----------|
| `input/practice-data.csv` | Original practice data (unmodified, synthetic) |
| `input/data-dictionary.csv` | Original field definitions |
| `input/validation-template.csv` | Original, empty validation template |
| `work/assumptions.md` | Input assumptions, constraints, **clock/reset assumptions**, limitations |
| `work/truth_table.md` | **Truth table deliverable** (full table, priority form, K-map) |
| `work/truth_table.csv` | Truth table with `derived_output` and `match` columns |
| `rtl/controller.v` | Verilog RTL of the specified logic |
| `tb/tb_controller.v` | Self-checking Verilog testbench (16 rows + validation cases) |
| `scripts/build_and_validate.py` | Python reference model, input checker, truth-table builder |
| `results/model_log.txt` | Evidence log from the Python reference model |
| `results/validation.csv` | Filled-in validation template |
| `results/model_waveform.png` | Timing diagram of all 16 cases from the reference model (`scripts/plot_waveform.py`) |
| `results/sim_log.txt` | Evidence log from the Verilog simulation (produced by step 2 below) |
| `results/controller.vcd` | Verilog waveform dump (produced by step 2 below; open in GTKWave) |

## Workflow (original → output)

```
input/practice-data.csv  (original, read-only)
        │  1. record assumptions + constraints       → work/assumptions.md
        │  2. check inputs, derive equation, compare  → work/truth_table.csv / .md
        │  3. reference model + validation cases      → results/model_log.txt, results/validation.csv
        │  4. RTL + self-checking testbench           → rtl/, tb/
        ▼  5. Verilog simulation                      → results/sim_log.txt, results/controller.vcd
```

No changes were made to the original data. The only additions are the `derived_output` and `match` columns, which are written to a separate file in `work/`.

## Tools

- Python 3 (standard library only, no packages needed)
- Icarus Verilog 11 or newer, plus GTKWave for waveforms. EDA Playground (online, free) also works.

## How to reproduce

Run these from the repository root:

```bash
# 1. Python reference model: truth table + validation (writes work/ and results/)
python3 scripts/build_and_validate.py

# 2. Verilog simulation
iverilog -g2012 -o sim rtl/controller.v tb/tb_controller.v
vvp sim | tee results/sim_log.txt

# 3. view the Verilog waveform
gtkwave results/controller.vcd

# 4. (optional) regenerate the reference-model timing diagram (needs matplotlib)
python3 scripts/plot_waveform.py
```

`results/model_waveform.png` shows the registered behaviour. The inputs for each case change on a falling edge and are sampled on the next rising edge, which is when `y` updates. `y` goes high only at the edge that samples T08. Reset clears it again at the following edge (T09).

Expected last line of `results/sim_log.txt`: `---- Summary: 20 PASS, 0 FAIL ----`
(16 truth-table rows, plus V01, V02a, V02b and V03).

## Validation cases

| test_id | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input: reset=0, enable=1, a=1, b=1 | Accepted; y=1 after one clock | Accepted; y=1 | PASS |
| T02 | Missing input: `input_b` blank | Rejected (C1 missing value), not filled in | Rejected: C1 missing value in `input_b` | PASS |
| T03 | Constraint violation: `input_a = 2` | Rejected (C2 not binary) | Rejected: C2 `input_a`='2' is not binary | PASS |

Evidence: `results/model_log.txt`. The Verilog testbench repeats the same cases (V01, V02a/V02b, V03) in `results/sim_log.txt`:

- **V02a:** `input_b` is undriven (X) while enabled. `y` becomes X, which shows that a missing input propagates and is not hidden.
- **V02b:** the same missing input with `reset = 1`. `y` is 0 because reset dominates.
- **V03:** `input_a = 2` on a 1-bit port is truncated to 0 by Verilog, so `y = 0`. This is why the illegal value must be caught by the input checker *before* it reaches the hardware.

## Assumptions and limitations

See `work/assumptions.md`. In short:

- Sync vs async reset cannot be distinguished from the truth table alone. Sync reset is a stated design choice.
- The design is behavioural RTL only. There is no timing, synthesis or gate-level analysis.
