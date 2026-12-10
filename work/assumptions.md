# Assumptions - Task 01 "Specify logic"

Recorded **before** any processing of the input data.

## 1. Input assumptions

| ID | Assumption |
|----|-----------|
| A1 | `input/practice-data.csv` is synthetic practice data (16 records, 6 fields). It is kept unmodified; all work happens on copies in `work/` and `results/`. |
| A2 | `case_id` is a text identifier (`T01`..`T16`) and is preserved as text. |
| A3 | `reset`, `enable`, `input_a`, `input_b` and `expected_output` are 1-bit binary values (0 or 1). They have no physical units. |
| A4 | Missing or empty values are **never filled in silently**. A record with a missing value is reported and rejected. |
| A5 | Field names are used exactly as given in `input/data-dictionary.csv`. |

## 2. Documented input constraints (used by validation)

| ID | Constraint | Action if violated |
|----|-----------|--------------------|
| C1 | Every field is present and non-empty. | Reject the record with a "missing value" error. |
| C2 | Every control/data field is exactly `0` or `1`. | Reject the record with a "not binary" error. |

## 3. Clock and reset assumptions

| ID | Assumption |
|----|-----------|
| K1 | The design has one clock, `clk`. All state updates happen on the **rising edge**. |
| K2 | The output `y` is **registered** (a flip-flop). It shows the result one clock edge after the inputs are applied. |
| K3 | Inputs are stable around the rising edge (setup/hold met). They are driven on the falling edge in the testbench. |
| K4 | `reset` is **active-high** and **synchronous**. It is sampled on the rising edge. |
| K5 | `reset` has the **highest priority**. When `reset = 1`, `y` becomes 0 regardless of `enable`, `input_a` and `input_b`. This is confirmed by rows T09-T16, including T16 where every other input is 1. |
| K6 | `enable` is **active-high**. When `enable = 0` (and `reset = 0`), `y` is **cleared to 0**. It does not hold its previous value. This is confirmed by rows T01-T04. |
| K7 | When `reset = 0` and `enable = 1`, `y = input_a AND input_b` (rows T05-T08). |
| K8 | At power-up, `y` is undefined until reset is applied. Reset must be held for at least one rising edge. The testbench holds it for two. |
| K9 | Each row of the truth table is one clock cycle, giving a steady-state output. |

## 4. Derived logic

```
y_next = ~reset & enable & input_a & input_b
       = Σm(7)          variable order: reset, enable, input_a, input_b
```

## 5. Limitations

- The truth table alone cannot tell a synchronous reset from an asynchronous one. Both give the same steady-state rows. Synchronous reset is a **design choice** (K4), not something the data proves.
- No timing, setup/hold or gate-level analysis is done. The design is behavioural RTL only.
- Behaviour with non-binary values (X/Z, or integers > 1) is covered only by the validation cases. It is not part of the specified function.
