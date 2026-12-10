# Truth table - Task 01 "Specify logic"

Source: `input/practice-data.csv` (synthetic). Generated and checked by `scripts/build_and_validate.py`. The machine-readable version is `work/truth_table.csv`.

**Function:** `y = ~reset & enable & input_a & input_b`  = Σm(7)

| case_id | reset | enable | input_a | input_b | expected_output | derived_output | match |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| T01 | 0 | 0 | 0 | 0 | 0 | 0 | Y |
| T02 | 0 | 0 | 0 | 1 | 0 | 0 | Y |
| T03 | 0 | 0 | 1 | 0 | 0 | 0 | Y |
| T04 | 0 | 0 | 1 | 1 | 0 | 0 | Y |
| T05 | 0 | 1 | 0 | 0 | 0 | 0 | Y |
| T06 | 0 | 1 | 0 | 1 | 0 | 0 | Y |
| T07 | 0 | 1 | 1 | 0 | 0 | 0 | Y |
| **T08** | **0** | **1** | **1** | **1** | **1** | **1** | **Y** |
| T09 | 1 | 0 | 0 | 0 | 0 | 0 | Y |
| T10 | 1 | 0 | 0 | 1 | 0 | 0 | Y |
| T11 | 1 | 0 | 1 | 0 | 0 | 0 | Y |
| T12 | 1 | 0 | 1 | 1 | 0 | 0 | Y |
| T13 | 1 | 1 | 0 | 0 | 0 | 0 | Y |
| T14 | 1 | 1 | 0 | 1 | 0 | 0 | Y |
| T15 | 1 | 1 | 1 | 0 | 0 | 0 | Y |
| T16 | 1 | 1 | 1 | 1 | 0 | 0 | Y |

**Result: 16 / 16 rows match.**

## Compressed (priority) form

| reset | enable | input_a | input_b | y (next clock) |
|:-:|:-:|:-:|:-:|:-:|
| 1 | x | x | x | 0 |
| 0 | 0 | x | x | 0 |
| 0 | 1 | a | b | a & b |

## K-map

Rows are `reset enable`, columns are `input_a input_b` (Gray-code order).

| reset,enable \ a,b | 00 | 01 | 11 | 10 |
|:-:|:-:|:-:|:-:|:-:|
| **00** | 0 | 0 | 0 | 0 |
| **01** | 0 | 0 | **1** | 0 |
| **11** | 0 | 0 | 0 | 0 |
| **10** | 0 | 0 | 0 | 0 |

There is one isolated 1, so there are no adjacent groupings and the minimal SOP is the single minterm `~reset·enable·a·b`.
