"""plot_waveform.py - timing diagram from the Python reference model.

Drives the 16 practice rows (after a 2-cycle power-up reset) through the
cycle-based model in build_and_validate.py and draws clk, inputs and the
registered output y. This is the REFERENCE MODEL waveform; the Verilog
waveform comes from results/controller.vcd (GTKWave).

Run from the project root:
    python3 scripts/plot_waveform.py      -> results/model_waveform.png
"""

import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_and_validate import ControllerModel  # noqa: E402

with open(os.path.join(ROOT, "input", "practice-data.csv"), newline="") as fh:
    rows = list(csv.DictReader(fh))

# cycle list: 2 reset cycles, then one cycle per practice row
stim = [("RST", 1, 0, 0, 0)] * 2 + [
    (r["case_id"], int(r["reset"]), int(r["enable"]),
     int(r["input_a"]), int(r["input_b"])) for r in rows
]

model = ControllerModel()
y = []
for _, r, e, a, b in stim:
    y.append(model.clock(r, e, a, b))   # y valid after this cycle's rising edge

n = len(stim)
# Timing: rising clock edges at t = 1..n, falling edges at half-integers.
# Case k (0-based) is applied at the falling edge t = k + 0.5, sampled at the
# rising edge t = k + 1, and y updates at that same edge t = k + 1.
T_END = n + 1.5

def step(values, offset, initial):
    xs, ys = [0], [initial]
    for k, v in enumerate(values):
        t = k + offset
        xs += [t, t]
        ys += [ys[-1], v]
    xs.append(T_END)
    ys.append(ys[-1])
    return xs, ys

signals = [
    ("reset",   [s[1] for s in stim], 0.5, 1),
    ("enable",  [s[2] for s in stim], 0.5, 0),
    ("input_a", [s[3] for s in stim], 0.5, 0),
    ("input_b", [s[4] for s in stim], 0.5, 0),
    ("y",       y,                    1.0, 0),   # 0 shown before first edge
]

fig, axes = plt.subplots(len(signals) + 1, 1, figsize=(14, 6.5), sharex=True)
# clock
cx, cy = [0], [0]
for k in range(1, n + 2):          # high on [k, k+0.5)
    cx += [k, k, k + 0.5, k + 0.5]
    cy += [0, 1, 1, 0]
axes[0].plot(cx, cy, color="#555", lw=1.2)
axes[0].set_ylabel("clk", rotation=0, ha="right", va="center")

for ax, (name, vals, off, init) in zip(axes[1:], signals):
    xs, ys = step(vals, off, init)
    ax.plot(xs, ys, color="#1f5fbf" if name != "y" else "#c0392b", lw=1.6)
    ax.set_ylabel(name, rotation=0, ha="right", va="center")

for ax in axes:
    ax.set_ylim(-0.3, 1.3)
    ax.set_yticks([])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    for k in range(1, n + 1):
        ax.axvline(k, color="#ddd", lw=0.6, zorder=0)
    ax.set_xlim(0, T_END)

axes[-1].set_xticks([k + 1 for k in range(n)])
axes[-1].set_xticklabels([s[0] for s in stim], fontsize=8)
axes[-1].set_xlabel("case sampled at this rising clock edge (grey lines). Inputs change "
                    "on the falling edge before it; y updates on the edge.")
fig.suptitle("Reference model waveform - y = ~reset & enable & a & b "
             "(sync active-high reset)  [synthetic practice data]", fontsize=11)
fig.tight_layout()
out = os.path.join(ROOT, "results", "model_waveform.png")
fig.savefig(out, dpi=150)
print(f"wrote {out}")
