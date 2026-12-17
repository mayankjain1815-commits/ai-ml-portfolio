# Automatic Room Lighting Controller (Software Simulation)

## 1. Project Title
**Automatic Room Lighting Controller**  
**Logic used:** Combinational logic (decision) + Sequential logic (memory/latching)

## 2. Aim
Design and simulate a controller that switches room lights **ON** when **occupancy is detected** and **ambient light is low**, and **retains the lighting state** until a **valid OFF condition** occurs.

## 3. Problem Statement / Requirement
- Turn lights ON when occupancy is detected and ambient light is low.
- Retain (remember) the lighting state until a valid OFF condition occurs.
- Valid OFF condition (chosen for a realistic, safe design): **room is unoccupied** (`O = 0`).
- The design must be implementable using combinational and sequential logic and simulated in software (DEEDS-equivalent logic simulation).

## 4. Inputs and Output
| Signal | Name | Type | Description |
|---|---|---:|---|
| `O` | Occupancy sensor | Input | `1` = person present, `0` = room empty |
| `A` | Ambient light sensor | Input | `1` = sufficient daylight/brightness, `0` = low/dark |
| `Q` | Light output | Output (state) | `1` = Light ON, `0` = Light OFF |

## 5. Design Overview
The controller is split into two parts, as required:

1. **Combinational logic** (decides *when* to turn ON/OFF based on current inputs)  
2. **Sequential logic** (stores the light state so it is retained)

### 5.1 Combinational Logic (Control Signals)
We derive two control signals for an SR latch:

- **Set (ON) condition:** occupied AND dark  
  `S = O · A'`
- **Reset (OFF) condition:** room empty  
  `R = O'`

Where `A'` means NOT A and `O'` means NOT O.

**Why this meets the requirement:**
- Lights turn ON only when needed: `O=1, A=0`.
- Lights retain their state when occupied but ambient becomes bright (`O=1, A=1 => S=0, R=0`, HOLD) — this satisfies “retain the lighting state until a valid OFF condition occurs”.
- Valid OFF condition is unoccupancy (`O=0 => R=1`), which safely turns lights OFF regardless of ambient light.

#### Truth Table (Combinational)
| O | A | S = O·A' | R = O' | Meaning |
|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 1 | RESET: room empty -> turn OFF |
| 0 | 1 | 0 | 1 | RESET: room empty -> turn OFF |
| 1 | 0 | 1 | 0 | SET: occupied and dark -> turn ON |
| 1 | 1 | 0 | 0 | HOLD: occupied but bright -> retain state |

> Note: The invalid SR case `S=1, R=1` **cannot occur** in this design because `R = O'` and `S = O·A'` are never 1 at the same time.

### 5.2 Sequential Logic (SR Latch - Memory)
An **SR latch (NOR-based)** stores the light state `Q`.

**Characteristic table (NOR SR latch):**
| S | R | Q(next) | Action |
|---:|---:|---|---|
| 0 | 0 | Q(prev) | Hold (retain state) |
| 0 | 1 | 0 | Reset (OFF) |
| 1 | 0 | 1 | Set (ON) |
| 1 | 1 | X | Invalid (not used) |

**NOR implementation equations (cross-coupled):**
- `Q   = NOR(R, Qn)`
- `Qn  = NOR(S, Q)`

This provides the required memory: once ON, the light remains ON until `R=1` (room empty).

## 6. Block Diagram / Logic Diagram (Text)
```
          (Ambient Light Sensor) A ----\
                                        (NOT)----\
                                                   (AND)---- S ----\
          (Occupancy Sensor) O ----------------------/               \
                                                                       > SR Latch (NOR) ---- Q (Light)
          (Occupancy Sensor) O ----(NOT)--------------------------- R ----/
```

**Components (for DEEDS / hardware):**
- 2 x NOT gates (for `A'` and `O'`)
- 1 x AND gate (for `S`)
- 2 x NOR gates (cross-coupled SR latch)
- Inputs: 2 switches/sensors (`O`, `A`)
- Output: 1 LED/lamp indicator (`Q`)

## 7. DEEDS Implementation Steps (Software Simulation in DEEDS)
1. Open DEEDS-DcS (Digital Circuit Simulator).
2. Place **2 input switches** and label them `O` (Occupancy) and `A` (Ambient Light).
3. Place **2 NOT gates**:
   - NOT1 input = `A`, output = `A'`
   - NOT2 input = `O`, output = `R` (also used as reset)
4. Place **1 AND gate**:
   - Inputs = `O` and `A'`
   - Output = `S`
5. Place **2 NOR gates** and cross-couple them to form an SR latch:
   - NOR_Q: inputs = `R` and `Qn`, output = `Q`
   - NOR_Qn: inputs = `S` and `Q`, output = `Qn`
6. Connect an **output probe/LED** to `Q` (label as `LIGHT`).
7. Simulate by toggling `O` and `A` in the following order (test cases below) and observe `Q`.

## 8. Simulation / Test Cases (Observed Output)
The following scenario-based simulation was executed using the project’s logic model (`simulation.py`). This mirrors the expected DEEDS behavior.

### 8.1 Timing/Scenario Table
| t | O | A | S=O.A' | R=O' | Q(Light) | State | Observation |
|---:|---:|---:|---:|---:|---:|---|---|
| 0 | 0 | 1 | 0 | 1 | 0 | OFF | Room empty, daylight -> light stays OFF |
| 1 | 0 | 0 | 0 | 1 | 0 | OFF | Room empty, dark/night -> light stays OFF |
| 2 | 1 | 0 | 1 | 0 | 1 | ON  | Person enters, dark -> light turns ON |
| 3 | 1 | 0 | 1 | 0 | 1 | ON  | Person still present, dark -> light remains ON |
| 4 | 1 | 1 | 0 | 0 | 1 | ON  | Ambient becomes bright -> HOLD (light remains ON) |
| 5 | 1 | 1 | 0 | 0 | 1 | ON  | Still occupied, bright -> HOLD (light remains ON) |
| 6 | 0 | 1 | 0 | 1 | 0 | OFF | Person leaves, bright -> light turns OFF |
| 7 | 0 | 0 | 0 | 1 | 0 | OFF | Empty and dark again -> light stays OFF |
| 8 | 1 | 0 | 1 | 0 | 1 | ON  | Person enters, dark -> light turns ON |
| 9 | 0 | 0 | 0 | 1 | 0 | OFF | Person leaves, dark -> light turns OFF (valid OFF condition) |
| 10 | 1 | 1 | 0 | 0 | 0 | OFF | Person enters, bright room -> light stays OFF (no need) |
| 11 | 1 | 0 | 1 | 0 | 1 | ON  | Ambient becomes low while occupied -> light turns ON |

### 8.2 Requirement Verification (from simulation)
- ON when occupied and ambient low (t=2): **PASS**
- Retains ON while occupied+dark (t=3): **PASS**
- Retains state until valid OFF (t=4 bright but occupied): **PASS**
- Turns OFF when room empty (t=6): **PASS**
- Stays OFF when empty and dark (t=7): **PASS**
- Turns OFF when person leaves in dark (t=9): **PASS**
- No ON when occupied but bright (t=10): **PASS**
- Turns ON when ambient goes low while occupied (t=11): **PASS**

**Result:** All checks passed.

## 9. Discussion
- The **combinational** part (`S = O·A'`, `R = O'`) ensures correct decisions from sensor inputs.
- The **sequential** SR latch ensures the light **remembers** its previous state (HOLD condition), which is essential when occupancy remains but ambient light changes.
- The chosen OFF condition (`O=0`) is practical and safe for rooms/hallways: the light turns off when no one is present, even if it is dark.

### Possible Enhancements (if implementing in hardware)
- Add a **timer (monostable/555 or counter)** to delay OFF (prevents flicker when occupancy sensor briefly drops).
- Use a **comparator** for the ambient light sensor (LDR + potentiometer) to produce a clean digital `A`.
- Use a **relay/driver transistor** to switch an actual lamp from the logic output.

## 10. Conclusion
An automatic room lighting controller was designed using combinational logic to generate SET/RESET signals and a NOR SR latch to retain the light state. The software simulation confirms that the light turns ON only when the room is occupied and dark, retains its state while occupied, and turns OFF when the room becomes empty (valid OFF condition).

## 11. One-Click Simulation Demo (For Presentation)
For easy demonstration:
1. Double-click `RUN_SIMULATION.command`. It runs the simulation in Terminal and opens `interactive_simulation.html` in the browser.
2. In the browser, press **Run Simulation** to animate all 12 steps and watch the LED/output change.
3. **Next Step** advances one step at a time; **Reset** starts again.
4. The **Occupancy O** and **Ambient A** buttons allow manual input testing.

The interactive page shows the LED state, current `S`/`R` values, action (SET/HOLD/RESET), event log, digital waveforms, truth tables, and the full scenario table. This is software simulation only; no hardware is used.

## 12. Files Included (Software)
- `09-automatic-room-lighting/simulation.py` – logic simulation script (combinational + SR latch)
- `09-automatic-room-lighting/simulation_output.txt` – captured simulation output
- `09-automatic-room-lighting/interactive_simulation.html` – one-click browser demo with Run/Next/Reset buttons
- `09-automatic-room-lighting/RUN_SIMULATION.command` – double-click launcher for Terminal output + browser demo
- `09-automatic-room-lighting/HOW_TO_SHOW.md` – short presentation instructions
- `09-automatic-room-lighting/REPORT.md` – this Markdown report
- `09-automatic-room-lighting/generate_report_pdf.py` – script used to generate the PDF
- `09-automatic-room-lighting/Automatic_Room_Lighting_Controller_Report.pdf` – PDF report
