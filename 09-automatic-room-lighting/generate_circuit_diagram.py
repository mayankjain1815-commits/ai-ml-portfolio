"""
Generate a circuit diagram for the Automatic Room Lighting Controller.

Output:
  - circuit_diagram.png

The diagram shows:
  - Inputs: O (Occupancy), A (Ambient Light)
  - Combinational logic: S = O·A', R = O'
  - Sequential logic: NOR-based SR latch storing Q (Light)
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "circuit_diagram.png"

W, H = 1600, 900
BG = (255, 255, 255)
INK = (30, 41, 51)
NAVY = (23, 54, 93)
BLUE = (47, 117, 181)
GREEN = (46, 125, 50)
RED = (198, 40, 40)
GRAY = (91, 101, 112)
LIGHT = (234, 242, 248)
WIRE = (40, 40, 40)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if bold:
        candidates += [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/Library/Fonts/Arial Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        candidates += [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/Library/Fonts/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


FONT = load_font(22)
FONT_SM = load_font(18)
FONT_XS = load_font(16)
FONT_B = load_font(22, bold=True)
FONT_TITLE = load_font(34, bold=True)
FONT_SUB = load_font(20, bold=True)
FONT_GATE = load_font(20, bold=True)


def text(draw: ImageDraw.ImageDraw, xy, s, font=FONT, fill=INK, anchor=None):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def line(draw, p1, p2, fill=WIRE, width=3):
    draw.line([p1, p2], fill=fill, width=width)


def dot(draw, p, r=5, fill=WIRE):
    x, y = p
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def arrow(draw, p1, p2, fill=WIRE, width=3, head=10):
    line(draw, p1, p2, fill=fill, width=width)
    x1, y1 = p1
    x2, y2 = p2
    # arrowhead at p2
    if x2 != x1:
        sign = 1 if x2 > x1 else -1
        draw.polygon([(x2, y2), (x2 - sign * head, y2 - head // 2), (x2 - sign * head, y2 + head // 2)], fill=fill)
    elif y2 != y1:
        sign = 1 if y2 > y1 else -1
        draw.polygon([(x2, y2), (x2 - head // 2, y2 - sign * head), (x2 + head // 2, y2 - sign * head)], fill=fill)


def draw_not_gate(draw, x, y, w=90, h=60, label="NOT"):
    """NOT gate: triangle pointing right with bubble. (x,y) is input tip center-left."""
    # triangle
    tip_x = x + w - 18
    top = y - h // 2
    bot = y + h // 2
    draw.polygon([(x, top), (x, bot), (tip_x, y)], outline=NAVY, fill=LIGHT, width=3)
    # bubble
    bx = tip_x + 8
    br = 8
    draw.ellipse((bx - br, y - br, bx + br, y + br), outline=NAVY, fill="white", width=3)
    text(draw, (x + 22, y), label, font=FONT_GATE, fill=NAVY, anchor="lm")
    # ports
    return (x, y), (bx + br, y)  # input, output


def draw_and_gate(draw, x, y, w=110, h=80, label="AND"):
    """AND gate with flat left and rounded right. (x,y) is center of left side."""
    left = x
    right = x + w
    top = y - h // 2
    bot = y + h // 2
    mid_x = x + w * 0.45
    # body: rectangle left + arc right
    # Draw as polygon + pie approximation
    draw.rectangle((left, top, mid_x, bot), outline=NAVY, fill=LIGHT, width=3)
    draw.pieslice((mid_x - (right - mid_x), top, right, bot), start=-90, end=90, outline=NAVY, fill=LIGHT, width=3)
    # Redraw left boundary to clean up
    draw.line([(left, top), (left, bot)], fill=NAVY, width=3)
    draw.line([(left, top), (mid_x, top)], fill=NAVY, width=3)
    draw.line([(left, bot), (mid_x, bot)], fill=NAVY, width=3)
    text(draw, (x + 28, y), label, font=FONT_GATE, fill=NAVY, anchor="lm")
    in1 = (left, y - h // 4)
    in2 = (left, y + h // 4)
    out = (right, y)
    return in1, in2, out


def draw_or_gate_body(draw, x, y, w=110, h=80):
    # not used, but kept simple
    pass


def draw_nor_gate(draw, x, y, w=120, h=80, label="NOR"):
    """Simplified NOR gate drawn as OR-shape + bubble."""
    left = x
    right = x + w
    top = y - h // 2
    bot = y + h // 2
    tip_x = right - 18

    # OR-like shape using arcs approximated by lines/curves
    # back curve
    back_pts = []
    for i in range(21):
        t = i / 20
        yy = top + t * h
        xx = left + 18 * (1 - (2 * t - 1) ** 2)
        back_pts.append((xx, yy))
    # top curve
    top_pts = []
    for i in range(21):
        t = i / 20
        xx = left + t * (tip_x - left)
        yy = top + 18 * (t ** 0.7) * (1 - t) * 0.3 + (top + (y - top) * (1 - (1 - t) ** 1.8))
        # simpler: quadratic-ish
    # Easier: draw a stylized OR using polygon + arc
    # We'll use a simple shape: curved back, curved top/bottom to tip.
    # Build points
    pts_top = []
    pts_bot = []
    for i in range(31):
        t = i / 30
        xx = left + 10 * (1 - (2 * t - 1) ** 2) + t * (tip_x - (left + 10))
        # top edge goes from (left,top) to (tip_x,y)
        y_top = top + (y - top) * (xx - left) / (tip_x - left) ** 1.0
        y_bot = bot - (bot - y) * (xx - left) / (tip_x - left) ** 1.0
        # make it curved
        y_top = top + (y - top) * (t ** 0.85)
        y_bot = bot - (bot - y) * (t ** 0.85)
        xxt = left + 15 * (1 - (2 * t - 1) ** 2) + t * (tip_x - left - 15 * 0)
        pts_top.append((xxt, y_top))
        pts_bot.append((xxt, y_bot))

    # Construct polygon
    poly = [(left, top)] + pts_top + [(tip_x, y)] + list(reversed(pts_bot)) + [(left, bot)]
    # back concave
    back = []
    for i in range(21):
        t = i / 20
        yy = top + t * h
        xx = left + 15 * (1 - (2 * t - 1) ** 2)
        back.append((xx, yy))
    poly2 = back + list(reversed(pts_top[1:])) + [(tip_x, y)] + pts_bot[1:] + [back[0]]
    draw.polygon(poly2, outline=NAVY, fill=LIGHT)
    draw.line(poly2 + [poly2[0]], fill=NAVY, width=3, joint="curve")

    # bubble
    bx = tip_x + 8
    br = 8
    draw.ellipse((bx - br, y - br, bx + br, y + br), outline=NAVY, fill="white", width=3)

    text(draw, (x + 38, y), label, font=FONT_GATE, fill=NAVY, anchor="lm")

    # input points on back curve
    in1_y = y - h // 4
    in2_y = y + h // 4
    # compute back curve x for these y positions
    def back_x(yy):
        t = (yy - top) / h
        return left + 15 * (1 - (2 * t - 1) ** 2)
    in1 = (back_x(in1_y), in1_y)
    in2 = (back_x(in2_y), in2_y)
    out = (bx + br, y)
    return in1, in2, out


def label_box(draw, x, y, text_s, font=FONT_B, fill=NAVY, bg=LIGHT, padding=8):
    bbox = draw.textbbox((0, 0), text_s, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.rectangle((x - padding, y - th // 2 - padding, x + tw + padding, y + th // 2 + padding), outline=fill, fill=bg, width=2)
    text(draw, (x, y), text_s, font=font, fill=fill, anchor="lm")


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Title
    text(draw, (W // 2, 38), "Automatic Room Lighting Controller - Circuit Diagram", font=FONT_TITLE, fill=NAVY, anchor="mt")
    text(draw, (W // 2, 78), "Combinational Logic (S, R generation) + Sequential Logic (NOR SR Latch)", font=FONT_SUB, fill=BLUE, anchor="mt")

    # Layout coordinates
    x_input = 120
    y_o = 260
    y_a = 470

    # Draw input labels
    text(draw, (x_input - 15, y_o), "O", font=FONT_B, fill=NAVY, anchor="rm")
    text(draw, (x_input - 15, y_o + 26), "(Occupancy)", font=FONT_XS, fill=GRAY, anchor="rm")
    text(draw, (x_input - 15, y_a), "A", font=FONT_B, fill=NAVY, anchor="rm")
    text(draw, (x_input - 15, y_a + 26), "(Ambient Light)", font=FONT_XS, fill=GRAY, anchor="rm")

    # Main wires from inputs
    line(draw, (x_input, y_o), (250, y_o))
    line(draw, (x_input, y_a), (250, y_a))

    # Junction on O line
    dot(draw, (250, y_o))
    # O goes rightward to AND top input area
    line(draw, (250, y_o), (520, y_o))
    # O goes down to NOT gate for R
    line(draw, (250, y_o), (250, 660))
    line(draw, (250, 660), (360, 660))

    # NOT gate for A (to get A')
    not_a_in, not_a_out = draw_not_gate(draw, 280, y_a, w=95, h=62, label="NOT")
    line(draw, (250, y_a), not_a_in)
    # A' wire to AND
    line(draw, not_a_out, (520, y_a))
    text(draw, ((not_a_out[0] + 520) // 2, y_a - 18), "A'", font=FONT_SM, fill=BLUE, anchor="mm")

    # AND gate for S = O.A'
    and_in1, and_in2, and_out = draw_and_gate(draw, 520, 365, w=120, h=90, label="AND")
    # Route O to AND input 1
    line(draw, (520, y_o), (and_in1[0], y_o))
    line(draw, (and_in1[0], y_o), and_in1)
    # Route A' to AND input 2
    line(draw, (520, y_a), and_in2)
    # S output
    line(draw, and_out, (760, and_out[1]))
    text(draw, ((and_out[0] + 760) // 2, and_out[1] - 20), "S = O · A'", font=FONT_SM, fill=GREEN, anchor="mm")

    # NOT gate for O (to get R = O')
    not_o_in, not_o_out = draw_not_gate(draw, 360, 660, w=95, h=62, label="NOT")
    # input already connected
    line(draw, not_o_out, (760, 660))
    text(draw, ((not_o_out[0] + 760) // 2, 660 - 20), "R = O'", font=FONT_SM, fill=RED, anchor="mm")

    # SR Latch (NOR)
    # Upper NOR takes R and Qn feedback
    nor1_in1, nor1_in2, nor1_out = draw_nor_gate(draw, 980, 300, w=130, h=90, label="NOR")
    # Lower NOR takes Q feedback and S
    nor2_in1, nor2_in2, nor2_out = draw_nor_gate(draw, 980, 560, w=130, h=90, label="NOR")

    # Route R to upper NOR input 1
    # R wire goes right then up to nor1_in1
    line(draw, (760, 660), (760, nor1_in1[1]))
    line(draw, (760, nor1_in1[1]), nor1_in1)
    dot(draw, (760, nor1_in1[1]))

    # Route S to lower NOR input 2
    line(draw, (760, and_out[1]), (760, nor2_in2[1]))
    line(draw, (760, nor2_in2[1]), nor2_in2)
    dot(draw, (760, nor2_in2[1]))

    # NOR outputs
    q_x = 1280
    q_y = nor1_out[1]
    qn_y = nor2_out[1]
    line(draw, nor1_out, (q_x, q_y))
    line(draw, nor2_out, (q_x, qn_y))

    # Output labels
    dot(draw, (1200, q_y))
    text(draw, (q_x + 15, q_y - 5), "Q", font=FONT_B, fill=GREEN, anchor="lm")
    text(draw, (q_x + 15, q_y + 22), "(Light ON/OFF)", font=FONT_XS, fill=GRAY, anchor="lm")
    text(draw, (q_x + 15, qn_y - 5), "Q'", font=FONT_B, fill=GRAY, anchor="lm")
    text(draw, (q_x + 15, qn_y + 22), "(Complement)", font=FONT_XS, fill=GRAY, anchor="lm")

    # Feedback cross-coupling
    # Q feeds back to lower NOR input 1 (nor2_in1)
    # Qn feeds back to upper NOR input 2 (nor1_in2)
    # Use routed wires around the outside
    feedback_right = 1220
    feedback_left = 900
    # Q line goes right then down then left then into nor2_in1
    line(draw, (1200, q_y), (feedback_right, q_y))
    line(draw, (feedback_right, q_y), (feedback_right, 430))
    line(draw, (feedback_right, 430), (feedback_left, 430))
    line(draw, (feedback_left, 430), (feedback_left, nor2_in1[1]))
    line(draw, (feedback_left, nor2_in1[1]), nor2_in1)

    # Qn line goes right then up then left then into nor1_in2
    line(draw, (1200, qn_y), (feedback_right + 30, qn_y))
    line(draw, (feedback_right + 30, qn_y), (feedback_right + 30, 430))
    line(draw, (feedback_right + 30, 430), (feedback_left - 30, 430))
    line(draw, (feedback_left - 30, 430), (feedback_left - 30, nor1_in2[1]))
    line(draw, (feedback_left - 30, nor1_in2[1]), nor1_in2)

    # Mark Q and Qn junctions
    dot(draw, (1200, q_y))
    dot(draw, (1200, qn_y))

    # Small labels on latch inputs
    text(draw, (nor1_in1[0] - 10, nor1_in1[1] - 14), "R", font=FONT_XS, fill=RED, anchor="rb")
    text(draw, (nor1_in2[0] - 10, nor1_in2[1] + 14), "Q'", font=FONT_XS, fill=GRAY, anchor="rt")
    text(draw, (nor2_in1[0] - 10, nor2_in1[1] - 14), "Q", font=FONT_XS, fill=GREEN, anchor="rb")
    text(draw, (nor2_in2[0] - 10, nor2_in2[1] + 14), "S", font=FONT_XS, fill=GREEN, anchor="rt")

    # Section boxes/labels
    # Combinational box
    draw.rectangle((210, 120, 700, 730), outline=(180, 200, 220), fill=None, width=2)
    text(draw, (455, 132), "COMBINATIONAL LOGIC", font=FONT_SUB, fill=BLUE, anchor="mt")
    # Sequential box
    draw.rectangle((860, 180, 1360, 650), outline=(180, 200, 220), fill=None, width=2)
    text(draw, (1110, 192), "SEQUENTIAL LOGIC (SR Latch)", font=FONT_SUB, fill=BLUE, anchor="mt")

    # Legend / equations box
    box_x, box_y = 80, 740
    draw.rectangle((box_x, box_y, 1520, 860), outline=NAVY, fill=(248, 251, 253), width=2)
    text(draw, (box_x + 20, box_y + 18), "Working:", font=FONT_B, fill=NAVY, anchor="lt")
    text(draw, (box_x + 130, box_y + 18),
         "S = O · A'  (SET when occupied AND dark)     |     R = O'  (RESET when room empty)     |     Q = NOR(R, Q'),  Q' = NOR(S, Q)",
         font=FONT_SM, fill=INK, anchor="lt")
    text(draw, (box_x + 130, box_y + 52),
         "HOLD: when O=1, A=1 => S=0, R=0, latch retains previous Q.     Invalid S=R=1 never occurs because O cannot be 0 and 1 simultaneously.",
         font=FONT_SM, fill=GRAY, anchor="lt")
    text(draw, (box_x + 130, box_y + 84),
         "Output: Q = 1 -> Light ON,  Q = 0 -> Light OFF",
         font=FONT_SM, fill=GREEN, anchor="lt")

    # Small note
    text(draw, (W - 20, H - 12), "Software simulation project - logic circuit diagram", font=FONT_XS, fill=GRAY, anchor="rb")

    img.save(OUT, format="PNG", dpi=(200, 200))
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
