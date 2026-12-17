"""
Generate a polished PDF report for the Automatic Room Lighting Controller
software simulation.

Run:
    python3 generate_report_pdf.py
"""

from __future__ import annotations

import html
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "Automatic_Room_Lighting_Controller_Report.pdf"

NAVY = colors.HexColor("#17365D")
BLUE = colors.HexColor("#2F75B5")
LIGHT_BLUE = colors.HexColor("#EAF2F8")
GREY = colors.HexColor("#5B6570")
GRID = colors.HexColor("#AAB7C4")
GREEN = colors.HexColor("#2E7D32")

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "ReportTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=23,
    leading=28,
    textColor=NAVY,
    spaceAfter=10,
)
subtitle_style = ParagraphStyle(
    "ReportSubtitle",
    parent=styles["Normal"],
    fontName="Helvetica",
    fontSize=12,
    leading=17,
    textColor=GREY,
    alignment=TA_CENTER,
    spaceAfter=18,
)
h1_style = ParagraphStyle(
    "H1",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=14,
    leading=18,
    textColor=NAVY,
    spaceBefore=12,
    spaceAfter=6,
)
h2_style = ParagraphStyle(
    "H2",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=11.5,
    leading=15,
    textColor=BLUE,
    spaceBefore=8,
    spaceAfter=4,
)
body_style = ParagraphStyle(
    "Body",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.5,
    leading=13.2,
    spaceAfter=5,
)
small_style = ParagraphStyle(
    "Small",
    parent=body_style,
    fontSize=8.2,
    leading=10.8,
    textColor=GREY,
)
cell_style = ParagraphStyle(
    "Cell",
    parent=body_style,
    fontSize=8,
    leading=10.2,
    spaceAfter=0,
)
cell_small_style = ParagraphStyle(
    "CellSmall",
    parent=cell_style,
    fontSize=7.2,
    leading=9,
)
code_style = ParagraphStyle(
    "Code",
    parent=body_style,
    fontName="Courier",
    fontSize=9,
    leading=12,
    backColor=LIGHT_BLUE,
    borderColor=BLUE,
    borderWidth=0.5,
    borderPadding=6,
    leftIndent=2,
    rightIndent=2,
    spaceBefore=4,
    spaceAfter=8,
)
caption_style = ParagraphStyle(
    "Caption",
    parent=small_style,
    alignment=TA_CENTER,
    spaceBefore=4,
    spaceAfter=10,
)


def esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def P(text: str, style: ParagraphStyle = body_style) -> Paragraph:
    return Paragraph(esc(text).replace("\n", "<br/>"), style)


def PC(text: str, style: ParagraphStyle = cell_style) -> Paragraph:
    return P(text, style)


def make_table(data, col_widths, font_size=8, header=True, repeat_rows=1):
    table = Table(data, colWidths=col_widths, repeatRows=repeat_rows if header else 0, hAlign="LEFT")
    style = [
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8FA")]),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    table.setStyle(TableStyle(style))
    return table


def draw_logic_diagram() -> Drawing:
    d = Drawing(480, 160)

    # Input switches
    for label, y in [("O", 125), ("A", 62)]:
        d.add(Rect(20, y - 10, 44, 22, fillColor=colors.white, strokeColor=NAVY, strokeWidth=1))
        d.add(String(30, y - 3, label, fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))

    # NOT gates
    for label, y in [("NOT", 125), ("NOT", 62)]:
        d.add(Rect(105, y - 11, 50, 22, fillColor=LIGHT_BLUE, strokeColor=BLUE, strokeWidth=1))
        d.add(String(116, y - 4, label, fontName="Helvetica-Bold", fontSize=8.5, fillColor=NAVY))

    # AND gate
    d.add(Rect(210, 97, 58, 26, fillColor=LIGHT_BLUE, strokeColor=BLUE, strokeWidth=1))
    d.add(String(228, 106, "AND", fontName="Helvetica-Bold", fontSize=9, fillColor=NAVY))

    # SR latch block
    d.add(Rect(325, 58, 100, 70, fillColor=colors.HexColor("#DDEBF7"), strokeColor=NAVY, strokeWidth=1.2))
    d.add(String(348, 105, "SR LATCH", fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))
    d.add(String(343, 91, "(NOR cross-coupled)", fontName="Helvetica", fontSize=7.5, fillColor=GREY))
    d.add(String(333, 72, "S", fontName="Helvetica-Bold", fontSize=8, fillColor=NAVY))
    d.add(String(333, 61, "R", fontName="Helvetica-Bold", fontSize=8, fillColor=NAVY))

    # Output lamp
    d.add(Rect(445, 87, 34, 22, fillColor=colors.white, strokeColor=NAVY, strokeWidth=1))
    d.add(String(453, 94, "Q", fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))

    # Wires
    wire = dict(strokeColor=NAVY, strokeWidth=1.2)
    d.add(Line(64, 125, 105, 125, **wire))          # O -> NOT
    d.add(Line(155, 125, 210, 110, **wire))         # O -> AND
    d.add(Line(64, 62, 105, 62, **wire))            # A -> NOT
    d.add(Line(155, 62, 210, 110, **wire))          # A' -> AND
    d.add(Line(268, 110, 325, 110, **wire))         # S -> latch
    d.add(Line(155, 62, 325, 64, **wire))           # R = O' -> latch
    d.add(Line(425, 98, 445, 98, **wire))           # Q -> output

    # Labels on wires
    d.add(String(170, 128, "O", fontSize=7, fillColor=GREY))
    d.add(String(169, 66, "A'", fontSize=7, fillColor=GREY))
    d.add(String(286, 114, "S = O·A'", fontSize=7.5, fillColor=GREY))
    d.add(String(235, 49, "R = O'", fontSize=7.5, fillColor=GREY))

    return d


TIMING_ROWS = [
    (0, 0, 1, 0, 1, 0, "Room empty, daylight -> light stays OFF"),
    (1, 0, 0, 0, 1, 0, "Room empty, dark/night -> light stays OFF"),
    (2, 1, 0, 1, 0, 1, "Person enters, dark -> light turns ON"),
    (3, 1, 0, 1, 0, 1, "Person still present, dark -> light remains ON"),
    (4, 1, 1, 0, 0, 1, "Ambient becomes bright -> HOLD (light remains ON)"),
    (5, 1, 1, 0, 0, 1, "Still occupied, bright -> HOLD (light remains ON)"),
    (6, 0, 1, 0, 1, 0, "Person leaves, bright -> light turns OFF"),
    (7, 0, 0, 0, 1, 0, "Empty and dark again -> light stays OFF"),
    (8, 1, 0, 1, 0, 1, "Person enters, dark -> light turns ON"),
    (9, 0, 0, 0, 1, 0, "Person leaves, dark -> light turns OFF (valid OFF condition)"),
    (10, 1, 1, 0, 0, 0, "Person enters, bright room -> light stays OFF (no need)"),
    (11, 1, 0, 1, 0, 1, "Ambient becomes low while occupied -> light turns ON"),
]


def draw_timing_diagram() -> Drawing:
    d = Drawing(480, 175)
    x0, x1 = 72.0, 462.0
    top = 145.0
    row_h = 24.0
    n = len(TIMING_ROWS)
    col_w = (x1 - x0) / n

    # Vertical time grid
    for i in range(n + 1):
        x = x0 + i * col_w
        d.add(Line(x, 30, x, top + 10, strokeColor=colors.HexColor("#D5DDE5"), strokeWidth=0.5))

    signals = [
        ("O", 1),
        ("A", 2),
        ("S", 3),
        ("R", 4),
        ("Q", 5),
    ]
    for name, idx in signals:
        base = top - (idx - 1) * row_h
        high = base + 12
        low = base
        d.add(String(24, base + 3, name, fontName="Helvetica-Bold", fontSize=9, fillColor=NAVY))
        prev = None
        for i, row in enumerate(TIMING_ROWS):
            val = row[idx]
            y = high if val else low
            xs = x0 + i * col_w
            xe = xs + col_w
            d.add(Line(xs, y, xe, y, strokeColor=NAVY, strokeWidth=1.5))
            if prev is not None and prev != val:
                y_from = high if prev else low
                y_to = high if val else low
                d.add(Line(xs, y_from, xs, y_to, strokeColor=NAVY, strokeWidth=1.5))
            elif i == 0:
                d.add(Line(xs, low, xs, y, strokeColor=NAVY, strokeWidth=1.5))
            prev = val

    # Time axis labels
    d.add(Line(x0, 25, x1, 25, strokeColor=NAVY, strokeWidth=0.8))
    for i in range(n):
        x = x0 + i * col_w
        d.add(String(x + col_w / 2 - 2, 12, str(i), fontName="Helvetica", fontSize=6.5, fillColor=GREY))
    d.add(String(24, 12, "t", fontName="Helvetica-Bold", fontSize=9, fillColor=NAVY))
    return d


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#C8D3DE"))
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, 1.45 * cm, A4[0] - 2 * cm, 1.45 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(2 * cm, 1.05 * cm, "Automatic Room Lighting Controller - Software Simulation Report")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, "Page %d" % doc.page)
    canvas.restoreState()


def build_story():
    story = []

    # Cover
    story.append(Spacer(1, 2.6 * cm))
    story.append(P("Automatic Room Lighting Controller", title_style))
    story.append(P("Software Simulation Report", subtitle_style))
    story.append(Spacer(1, 0.4 * cm))

    cover_data = [
        [PC("Project logic", cell_style), PC("Combinational decision logic + sequential SR latch memory", cell_style)],
        [PC("Implementation mode", cell_style), PC("Software simulation only (DEEDS-equivalent logic model)", cell_style)],
        [PC("Inputs", cell_style), PC("O = Occupancy, A = Ambient light", cell_style)],
        [PC("Output", cell_style), PC("Q = Light state (ON/OFF)", cell_style)],
        [PC("Simulation result", cell_style), PC("All requirement checks passed", cell_style)],
    ]
    cover = make_table(cover_data, [130, 350], font_size=9, header=False, repeat_rows=0)
    cover.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BLUE),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
    ]))
    story.append(cover)
    story.append(Spacer(1, 0.8 * cm))
    story.append(P("Generated from simulation.py; all tables and waveforms in this report are taken from the simulated logic.", caption_style))
    story.append(PageBreak())

    # 1 Aim
    story.append(P("1. Aim", h1_style))
    story.append(P(
        "Design and simulate a controller that switches room lights ON when occupancy is detected "
        "and ambient light is low, and retains the lighting state until a valid OFF condition occurs."
    ))

    # 2 Requirement
    story.append(P("2. Requirement and Assumptions", h1_style))
    story.append(P("The controller uses two sensor inputs and one retained output:"))
    req_data = [[PC(x, cell_style) for x in ["Signal", "Type", "Meaning"]]]
    req_data += [
        [PC("O"), PC("Input"), PC("Occupancy sensor: 1 = person present, 0 = room empty")],
        [PC("A"), PC("Input"), PC("Ambient light sensor: 1 = sufficient light, 0 = low/dark")],
        [PC("Q"), PC("Output/state"), PC("Light: 1 = ON, 0 = OFF")],
    ]
    story.append(make_table(req_data, [60, 80, 340]))
    story.append(Spacer(1, 4))
    story.append(P(
        "Valid OFF condition chosen: O = 0 (room empty). This is safe and practical: the light turns off "
        "when nobody is present, regardless of ambient light."
    ))

    # 3 Design overview
    story.append(P("3. Design Overview", h1_style))
    story.append(P(
        "The design is divided into the two logic parts required by the project title: combinational logic "
        "decides when to SET or RESET, and sequential logic stores the light state."
    ))

    story.append(P("3.1 Combinational Logic", h2_style))
    story.append(P(
        "Set and reset signals for the SR latch are generated from the present sensor inputs:"
    ))
    story.append(P("S = O · A'        (SET / turn ON when occupied AND dark)\nR = O'             (RESET / turn OFF when room empty)", code_style))
    story.append(P(
        "The invalid SR condition S = 1, R = 1 cannot occur because S requires O = 1 while R requires O = 0."
    ))

    comb_data = [[PC(x, cell_style) for x in ["O", "A", "S = O·A'", "R = O'", "Meaning"]]]
    comb_data += [
        [PC("0"), PC("0"), PC("0"), PC("1"), PC("RESET: room empty -> turn OFF")],
        [PC("0"), PC("1"), PC("0"), PC("1"), PC("RESET: room empty -> turn OFF")],
        [PC("1"), PC("0"), PC("1"), PC("0"), PC("SET: occupied and dark -> turn ON")],
        [PC("1"), PC("1"), PC("0"), PC("0"), PC("HOLD: occupied but bright -> retain state")],
    ]
    story.append(make_table(comb_data, [40, 40, 80, 70, 250]))
    story.append(Spacer(1, 4))

    story.append(P("3.2 Sequential Logic - SR Latch", h2_style))
    story.append(P(
        "A NOR-based cross-coupled SR latch stores Q. Its characteristic equation is "
        "Q_next = S + R'·Q, subject to S·R = 0."
    ))
    sr_data = [[PC(x, cell_style) for x in ["S", "R", "Q(next)", "Action"]]]
    sr_data += [
        [PC("0"), PC("0"), PC("Q(prev)"), PC("Hold / retain state")],
        [PC("0"), PC("1"), PC("0"), PC("Reset / OFF")],
        [PC("1"), PC("0"), PC("1"), PC("Set / ON")],
        [PC("1"), PC("1"), PC("X"), PC("Invalid (not used in this design)")],
    ]
    story.append(make_table(sr_data, [50, 50, 90, 290]))
    story.append(Spacer(1, 4))
    story.append(P(
        "Internal NOR equations: Q = NOR(R, Qn), Qn = NOR(S, Q). The memory element provides the HOLD "
        "behaviour required when occupancy remains but ambient conditions change."
    ))

    # 4 Logic diagram
    story.append(P("4. Logic Diagram / Circuit Diagram", h1_style))
    diagram_path = HERE / "circuit_diagram.png"
    if diagram_path.exists():
        story.append(KeepTogether([
            RLImage(str(diagram_path), width=17.0*cm, height=9.56*cm),
            P("Figure 1: Circuit diagram showing combinational logic (S=O.A', R=O') and NOR SR latch (sequential logic).", caption_style),
        ]))
    else:
        story.append(KeepTogether([
            draw_logic_diagram(),
            P("Figure 1: Block-level logic diagram of the controller.", caption_style),
        ]))
    story.append(P(
        "Components: two NOT gates (A', O'), one AND gate (S), two cross-coupled NOR gates (SR latch), "
        "two sensor inputs, and one light indicator output."
    ))

    # 5 DEEDS steps
    story.append(P("5. DEEDS Implementation Steps", h1_style))
    steps = [
        "Open DEEDS-DcS (Digital Circuit Simulator).",
        "Place two input switches and label them O (Occupancy) and A (Ambient Light).",
        "Place NOT gates to generate A' and O'.",
        "Place an AND gate with inputs O and A'; label its output S.",
        "Place two NOR gates and cross-couple them to form an SR latch.",
        "Connect S to the SET input and R = O' to the RESET input of the latch.",
        "Connect the latch output Q to an LED/probe labelled LIGHT.",
        "Toggle O and A through the test cases and observe Q.",
    ]
    for i, step in enumerate(steps, 1):
        story.append(P(f"{i}. {step}"))

    # 6 Simulation
    story.append(PageBreak())
    story.append(P("6. Simulation Output", h1_style))
    story.append(P(
        "The following timing table was produced by software simulation of the same combinational and "
        "sequential logic that is built in DEEDS."
    ))

    timing_header = ["t", "O", "A", "S", "R", "Q", "State", "Observation"]
    timing_data = [[PC(x, cell_style) for x in timing_header]]
    for row in TIMING_ROWS:
        t, o, a, s, r, q, note = row
        timing_data.append([
            PC(str(t), cell_small_style),
            PC(str(o), cell_small_style),
            PC(str(a), cell_small_style),
            PC(str(s), cell_small_style),
            PC(str(r), cell_small_style),
            PC(str(q), cell_small_style),
            PC("ON" if q else "OFF", cell_small_style),
            PC(note, cell_small_style),
        ])
    story.append(make_table(timing_data, [25, 20, 20, 22, 22, 22, 40, 309], font_size=7.2))
    story.append(Spacer(1, 8))

    story.append(KeepTogether([
        draw_timing_diagram(),
        P("Figure 2: Simulated digital waveforms for O, A, S, R and Q.", caption_style),
    ]))

    story.append(P("6.1 Requirement Verification", h2_style))
    checks = [
        ("ON when occupied and ambient low (t=2)", "PASS"),
        ("Retains ON while occupied and dark (t=3)", "PASS"),
        ("Retains state until valid OFF (t=4, bright but occupied)", "PASS"),
        ("Turns OFF when room empty (t=6)", "PASS"),
        ("Stays OFF when empty and dark (t=7)", "PASS"),
        ("Turns OFF when person leaves in dark (t=9)", "PASS"),
        ("No ON when occupied but bright (t=10)", "PASS"),
        ("Turns ON when ambient goes low while occupied (t=11)", "PASS"),
    ]
    check_data = [[PC("Requirement check", cell_style), PC("Result", cell_style)]]
    for name, result in checks:
        result_para = Paragraph(f'<font color="#2E7D32"><b>{esc(result)}</b></font>', cell_style)
        check_data.append([PC(name), result_para])
    tbl = make_table(check_data, [380, 100], font_size=8.5)
    story.append(tbl)
    story.append(Spacer(1, 5))
    story.append(P("Result: ALL CHECKS PASSED.", ParagraphStyle("Pass", parent=body_style, textColor=GREEN, fontName="Helvetica-Bold")))

    # 7 Discussion
    story.append(PageBreak())
    story.append(P("7. Discussion", h1_style))
    story.append(P(
        "The combinational stage produces SET only when the room is occupied and dark, and RESET only "
        "when the room is empty. The SR latch then retains the previous output whenever neither condition "
        "is active. This is essential for the HOLD behaviour: if daylight or another light source makes the "
        "room bright while it is still occupied, the controller does not switch the lamp OFF."
    ))
    story.append(P(
        "The chosen OFF condition avoids unnecessary switching and is suitable for rooms, corridors and "
        "public areas. In hardware, an LDR with a comparator can generate A, an occupancy sensor can "
        "generate O, and a transistor/relay driver can switch the actual lamp from Q."
    ))

    # 8 Conclusion
    story.append(P("8. Conclusion", h1_style))
    story.append(P(
        "An automatic room lighting controller was designed using combinational logic to generate "
        "SET/RESET signals and a NOR SR latch to retain the lighting state. Software simulation confirms "
        "that the light turns ON only when the room is occupied and dark, remains ON until a valid OFF "
        "condition occurs, and turns OFF when the room becomes empty."
    ))

    # 9 One-click demo
    story.append(P("9. One-Click Simulation Demo", h1_style))
    demo_steps = [
        "Double-click RUN_SIMULATION.command. It runs simulation.py in Terminal and opens the interactive page in your browser.",
        "In the browser, press Run Simulation to animate all 12 steps and watch the LED/output change.",
        "Use Next Step to advance one step at a time, and Reset to start again.",
        "Toggle Occupancy O or Ambient A to test inputs manually.",
    ]
    for i, step in enumerate(demo_steps, 1):
        story.append(P(f"{i}. {step}"))
    story.append(P(
        "The interactive page displays the LED state, S/R values, SET/HOLD/RESET action, event log, "
        "timing waveforms, truth tables and the full scenario table. This is software simulation only; "
        "no hardware is used."
    ))

    # 10 Files
    story.append(P("10. Included Files", h1_style))
    file_data = [[PC("File", cell_style), PC("Description", cell_style)]]
    file_data += [
        [PC("simulation.py"), PC("Software logic simulation script")],
        [PC("simulation_output.txt"), PC("Captured simulation output")],
        [PC("interactive_simulation.html"), PC("One-click browser demo with Run/Next/Reset buttons")],
        [PC("RUN_SIMULATION.command"), PC("Double-click launcher for Terminal output + browser demo")],
        [PC("HOW_TO_SHOW.md"), PC("Short presentation instructions")],
        [PC("REPORT.md"), PC("Source Markdown report")],
        [PC("generate_report_pdf.py"), PC("Script used to generate this PDF")],
        [PC("Automatic_Room_Lighting_Controller_Report.pdf"), PC("This PDF report")],
    ]
    story.append(make_table(file_data, [210, 270], font_size=8.5))

    return story


def main() -> None:
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Automatic Room Lighting Controller - Software Simulation Report",
        author="Project Group",
        subject="Combinational and sequential logic simulation",
    )
    doc.build(build_story(), onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF created: {OUT}")


if __name__ == "__main__":
    main()
