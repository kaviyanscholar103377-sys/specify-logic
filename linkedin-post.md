# LinkedIn post (draft - copy, edit, then post publicly)

Replace <REPO-LINK> with your GitHub repository URL before posting.

---

VLSI Design Internship - Task 01: Specify logic ✅

The task was to turn a 16-row practice truth table for a small digital controller into a precise logic specification.

What I did:
🔹 Derived the function: y = ~reset & enable & input_a & input_b. That is a single minterm, Σm(7), confirmed with a K-map.
🔹 Wrote the clock/reset assumptions explicitly: rising-edge registered output, synchronous active-high reset with the highest priority, and enable-low clears the output rather than holding it.
🔹 Noted a limitation: the truth table alone can't tell sync reset from async reset, so I stated that as a design choice.
🔹 Implemented it in Verilog with a self-checking testbench, and built a Python reference model and input checker.

Validation:
✔ 16/16 truth-table rows match
✔ Normal case: a=b=enable=1 → y=1
✔ Missing input → rejected, never silently filled. In simulation an X input propagates to y, and reset still forces 0.
✔ Illegal value (input_a = 2) → rejected. A 1-bit Verilog port would silently truncate it to 0, which is why the check happens before the hardware.

Everything, including the assumptions, logs and reproduction steps, is in the repo: <REPO-LINK>

All data used is synthetic practice data.

#VLSI #DigitalDesign #Verilog #RTL #Verification #Internship
