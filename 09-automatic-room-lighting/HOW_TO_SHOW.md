# How to Show the Simulation (One Click)

## Option A — One-click launcher (recommended)
1. Double-click **`RUN_SIMULATION.command`**.
2. Terminal will run the logic simulation and print the full output.
3. Your browser will automatically open the interactive simulation page.

In the browser page:
- Click **Run Simulation** to animate all 12 steps and see the LED/output change.
- Click **Next Step** to go step by step.
- Click **Reset** to start again.
- Click the **Occupancy O** or **Ambient A** buttons to test inputs manually.

## Option B — Direct interactive page
Double-click **`interactive_simulation.html`**. It opens in your browser; then press **Run Simulation**.

## What is shown
- LED output `Q` turning ON/OFF
- Current `S` and `R` values and action: SET / HOLD / RESET
- Event log with `O`, `A`, `S`, `R`, `Q(prev)`, `Q` and observation
- Digital timing waveforms for `O`, `A`, `S`, `R`, `Q`
- Combinational truth table and SR latch table
- Full scenario/reference table

## Notes
- This is **software simulation only**; no hardware is used.
- The output is the same logic that would be built in DEEDS:
  `S = O·A'`, `R = O'`, and a NOR SR latch storing `Q`.
