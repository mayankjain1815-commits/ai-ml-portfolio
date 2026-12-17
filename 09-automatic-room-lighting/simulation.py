"""
Automatic Room Lighting Controller - Logic Simulation

Inputs:
  O (Occupancy)      : 1 = person detected, 0 = no person
  A (Ambient Light)  : 1 = sufficient ambient light, 0 = low/dark

Combinational logic:
  S (Set/ON)   = O AND (NOT A)   -> turn light ON when occupied and dark
  R (Reset/OFF)= NOT O            -> turn light OFF when room is empty

Sequential logic:
  SR Latch (NOR-based) retains output Q (Light)
    Q_next = S + (NOT R) * Q, with invalid state S=R=1 excluded by design

This script simulates the controller over a sequence of real-world scenarios
and prints a timing/state table suitable for inclusion in the project report.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Step:
    t: int
    occupancy: int
    ambient_light: int
    note: str


def nor(a: int, b: int) -> int:
    return 1 if (a == 0 and b == 0) else 0


def sr_latch_nor(s: int, r: int, q_prev: int) -> int:
    """NOR-based SR latch.

    NOR latch equations (cross-coupled):
      Q   = NOR(R, Qn)
      Qn  = NOR(S, Q)

    For simulation we resolve the stable state deterministically.
    The design guarantees S and R are never 1 at the same time.
    """
    if s == 1 and r == 1:
        # Invalid for NOR SR latch; should not occur in this design.
        return -1

    # Iterate to stable state (handles feedback).
    q = q_prev
    qn = 1 - q_prev
    for _ in range(10):
        q_next = nor(r, qn)
        qn_next = nor(s, q_next)
        if q_next == q and qn_next == qn:
            break
        q, qn = q_next, qn_next
    return q


def simulate(steps: List[Step]) -> List[dict]:
    q = 0  # Light initially OFF
    rows = []
    for step in steps:
        o = step.occupancy
        a = step.ambient_light
        s = o & (1 - a)   # ON condition: occupied AND dark
        r = 1 - o          # OFF condition: room empty
        q = sr_latch_nor(s, r, q)
        rows.append(
            {
                "t": step.t,
                "O": o,
                "A": a,
                "S=O.A'": s,
                "R=O'": r,
                "Q(Light)": q,
                "State": "ON" if q == 1 else "OFF",
                "Note": step.note,
            }
        )
    return rows


def print_table(rows: List[dict]) -> None:
    headers = ["t", "O", "A", "S=O.A'", "R=O'", "Q(Light)", "State", "Note"]
    widths = {h: len(h) for h in headers}
    for row in rows:
        for h in headers:
            widths[h] = max(widths[h], len(str(row[h])))

    def fmt_row(row: dict) -> str:
        return " | ".join(str(row[h]).ljust(widths[h]) for h in headers)

    header_line = " | ".join(h.ljust(widths[h]) for h in headers)
    sep = "-+-".join("-" * widths[h] for h in headers)
    print(header_line)
    print(sep)
    for row in rows:
        print(fmt_row(row))


def print_truth_table() -> None:
    print("=== Combinational Logic Truth Table (S, R) ===")
    print("O A | S=O.A' R=O' | Meaning")
    print("----+-----------+------------------------------------------")
    for o in (0, 1):
        for a in (0, 1):
            s = o & (1 - a)
            r = 1 - o
            if s == 1 and r == 0:
                meaning = "SET: occupied and dark -> turn ON"
            elif s == 0 and r == 1:
                meaning = "RESET: room empty -> turn OFF"
            elif s == 0 and r == 0:
                meaning = "HOLD: occupied but bright -> retain state"
            else:
                meaning = "INVALID (does not occur in this design)"
            print(f"{o} {a} |   {s}      {r}   | {meaning}")
    print()

    print("=== SR Latch (NOR) Characteristic Table ===")
    print("S R | Q(next) | Action")
    print("----+---------+--------")
    cases = [(0, 0, "Hold"), (0, 1, "Reset (OFF)"), (1, 0, "Set (ON)"), (1, 1, "Invalid")]
    for s, r, action in cases:
        qn = "Q(prev)" if (s, r) == (0, 0) else ("0" if r == 1 and s == 0 else ("1" if s == 1 and r == 0 else "X"))
        print(f"{s} {r} |   {qn:>6} | {action}")
    print()


def main() -> None:
    # Scenario-based simulation (models real usage over time).
    steps = [
        Step(0, 0, 1, "Room empty, daylight -> light stays OFF"),
        Step(1, 0, 0, "Room empty, dark/night -> light stays OFF"),
        Step(2, 1, 0, "Person enters, dark -> light turns ON"),
        Step(3, 1, 0, "Person still present, dark -> light remains ON"),
        Step(4, 1, 1, "Lights/ambient becomes bright -> HOLD (light remains ON)"),
        Step(5, 1, 1, "Still occupied, bright -> HOLD (light remains ON)"),
        Step(6, 0, 1, "Person leaves, bright -> light turns OFF"),
        Step(7, 0, 0, "Empty and dark again -> light stays OFF"),
        Step(8, 1, 0, "Person enters, dark -> light turns ON"),
        Step(9, 0, 0, "Person leaves, dark -> light turns OFF (valid OFF condition)"),
        Step(10, 1, 1, "Person enters, bright room -> light stays OFF (no need)"),
        Step(11, 1, 0, "Ambient becomes low while occupied -> light turns ON"),
    ]

    print_truth_table()
    rows = simulate(steps)
    print("=== Timing Simulation (Scenario) ===")
    print_table(rows)

    # Verify key requirements.
    print()
    print("=== Requirement Checks ===")
    checks = [
        ("ON when occupied and ambient low (t=2)", rows[2]["Q(Light)"] == 1),
        ("Retains ON while occupied+dark (t=3)", rows[3]["Q(Light)"] == 1),
        ("Retains state until valid OFF (t=4 bright but occupied)", rows[4]["Q(Light)"] == 1),
        ("Turns OFF when room empty (t=6)", rows[6]["Q(Light)"] == 0),
        ("Stays OFF when empty and dark (t=7)", rows[7]["Q(Light)"] == 0),
        ("Turns OFF when person leaves in dark (t=9)", rows[9]["Q(Light)"] == 0),
        ("No ON when occupied but bright (t=10)", rows[10]["Q(Light)"] == 0),
        ("Turns ON when ambient goes low while occupied (t=11)", rows[11]["Q(Light)"] == 1),
    ]
    all_ok = True
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        all_ok = all_ok and ok
    print()
    print("ALL CHECKS PASSED" if all_ok else "SOME CHECKS FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
