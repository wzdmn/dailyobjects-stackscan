#!/usr/bin/env python3
"""StackScan design boards — programmatic vector-style renders with PIL.
Drawn at 2x supersampling, downscaled to 2400x1700 PNG."""
from PIL import Image, ImageDraw, ImageFont
import math, os

S = 2                      # supersample factor
W, H = 2400, 1700
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

# palette — warm paper, ink, DailyObjects Stack range colours
BG     = (244, 241, 234)
PAPER  = (255, 253, 248)
INK    = (26, 29, 33)
MUTED  = (105, 110, 118)
CORAL  = (255, 107, 74)
CORAL_D= (214, 74, 45)
TEAL   = (31, 122, 109)
BLUE   = (43, 94, 167)
GREY   = (140, 146, 153)
LGREY  = (216, 214, 206)
CHAR   = (38, 41, 46)
GREEN_C= (64, 145, 108)
AMBER  = (255, 176, 32)
GLASS  = (24, 34, 44)
WHITE  = (255, 255, 255)

FDIR = "/usr/share/fonts/truetype/noto/"
def font(size, bold=False):
    return ImageFont.truetype(FDIR + ("NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"),
                              int(size * S))

class Board:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), BG)
        self.d = ImageDraw.Draw(self.img, "RGBA")
    def save(self, name):
        self.img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name))
        print("saved", name)
    # --- primitives (logical coords) ---
    def rr(self, box, r, fill=None, outline=None, width=2):
        x0, y0, x1, y1 = [v * S for v in box]
        self.d.rounded_rectangle([x0, y0, x1, y1], radius=r * S, fill=fill,
                                 outline=outline, width=int(width * S))
    def rect(self, box, fill=None, outline=None, width=2):
        x0, y0, x1, y1 = [v * S for v in box]
        self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=int(width * S))
    def ell(self, box, fill=None, outline=None, width=2):
        x0, y0, x1, y1 = [v * S for v in box]
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=int(width * S))
    def line(self, pts, fill=INK, width=3):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")
    def poly(self, pts, fill=None, outline=None, width=2):
        p = [(x * S, y * S) for x, y in pts]
        if fill: self.d.polygon(p, fill=fill)
        if outline: self.d.line(p + [p[0]], fill=outline, width=int(width * S), joint="curve")
    def text(self, xy, s, size=30, bold=False, fill=INK, anchor="la", spacing=6):
        self.d.multiline_text((xy[0] * S, xy[1] * S), s, font=font(size, bold),
                              fill=fill, anchor=anchor, spacing=spacing * S)
    def tw(self, s, size=30, bold=False):
        return self.d.textlength(s, font=font(size, bold)) / S
    def wrap(self, xy, s, size, maxw, bold=False, fill=INK, lh=1.35, anchor="la"):
        words, lines, cur = s.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if self.tw(t, size, bold) <= maxw: cur = t
            else: lines.append(cur); cur = w
        if cur: lines.append(cur)
        self.text(xy, "\n".join(lines), size, bold, fill, anchor, spacing=size * (lh - 1))
        return len(lines) * size * lh
    def shadow(self, box, r, dy=14, alpha=46):
        x0, y0, x1, y1 = box
        for i in range(6, 0, -1):
            self.rr([x0 - i * 2, y0 + dy - i, x1 + i * 2, y1 + dy + i], r + i * 2,
                    fill=(30, 30, 40, alpha // i))
    def chip(self, xy, s, fill=CORAL, fg=WHITE, size=26):
        w = self.tw(s, size, True) + 44
        self.rr([xy[0], xy[1], xy[0] + w, xy[1] + size + 26], (size + 26) / 2, fill=fill)
        self.text((xy[0] + w / 2, xy[1] + (size + 26) / 2), s, size, True, fg, "mm")
        return w
    def header(self, kicker, title, page):
        self.rect([0, 0, W, 14], fill=CORAL)
        self.text((90, 64), kicker, 27, True, CORAL_D)
        self.text((90, 104), title, 64, True, INK)
        self.text((W - 90, 78), page, 27, True, MUTED, "ra")
        self.text((W - 90, 118), "DailyObjects Reimagine  ·  Design Burger", 24, False, MUTED, "ra")
    def footer(self, note="Concept render — not to production scale. Four-dot positions to be verified against the official CAD file."):
        self.line([(90, H - 92), (W - 90, H - 92)], LGREY, 2)
        self.text((90, H - 72), note, 23, False, MUTED)
        self.text((W - 90, H - 72), "STACKSCAN", 23, True, MUTED, "ra")
    def callout(self, pt, label_xy, title, body, side="r", maxw=430):
        x, y = pt; lx, ly = label_xy
        elbow_x = lx - 26 if side == "r" else lx + maxw + 26
        self.line([pt, (elbow_x, y), (elbow_x, ly + 18)], MUTED, 2.5)
        self.ell([x - 9, y - 9, x + 9, y + 9], fill=CORAL, outline=WHITE, width=3)
        self.text((lx, ly), title, 31, True, INK)
        self.wrap((lx, ly + 44), body, 26, maxw, fill=(70, 75, 82))

# ---------- product drawing ----------
def draw_phone(b, x, y, w, case=CORAL, dots=True):
    """Back of iPhone in Stack case. Returns height."""
    h = w * 2.06
    b.shadow([x, y, x + w, y + h], w * 0.14)
    b.rr([x, y, x + w, y + h], w * 0.14, fill=case)
    b.rr([x + 7, y + 7, x + w - 7, y + h - 7], w * 0.125, outline=(255, 255, 255, 90), width=2)
    # camera plateau
    cw = w * 0.46
    b.rr([x + w * 0.07, y + w * 0.07, x + w * 0.07 + cw, y + w * 0.07 + cw], w * 0.11,
         fill=tuple(max(0, c - 22) for c in case))
    for dx, dy in [(0.17, 0.17), (0.17, 0.37), (0.37, 0.27)]:
        cx, cy, r = x + w * dx, y + w * dy, w * 0.085
        b.ell([cx - r, cy - r, cx + r, cy + r], fill=CHAR)
        b.ell([cx - r * .55, cy - r * .55, cx + r * .55, cy + r * .55], fill=(52, 72, 96))
        b.ell([cx - r * .2, cy - r * .45, cx + r * .05, cy - r * .2], fill=(190, 215, 240))
    fx, fy = x + w * 0.44, y + w * 0.15
    b.ell([fx - 9, fy - 9, fx + 9, fy + 9], fill=(255, 240, 200))
    if dots:
        draw_dots(b, x, y + h, w)
    return h

def dot_xs(x, w):
    return [x + w * f for f in (0.20, 0.40, 0.60, 0.80)]

def draw_dots(b, x, bottom, w, r=None, fill=CHAR):
    r = r or w * 0.045
    cy = bottom - w * 0.11
    for cx in dot_xs(x, w):
        b.ell([cx - r, cy - r, cx + r, cy + r], fill=fill)
        b.ell([cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45], fill=(255, 255, 255, 70))
    return cy

def draw_module(b, x, y, w, body=CHAR, accent=CORAL, open_flap=False, label=True):
    """StackScan module back view. y = top. Returns height (module zone)."""
    h = w * 1.18
    b.shadow([x, y, x + w, y + h], w * 0.10, dy=10)
    b.rr([x, y, x + w, y + h], w * 0.10, fill=body)
    b.rr([x + 6, y + 6, x + w - 6, y + h - 6], w * 0.09, outline=(255, 255, 255, 55), width=2)
    # scan window (top zone)
    sw, sh = w * 0.62, h * 0.30
    sx, sy = x + (w - sw) / 2, y + h * 0.07
    b.rr([sx, sy, sx + sw, sy + sh], 26, fill=GLASS)
    b.rr([sx + 8, sy + 8, sx + sw - 8, sy + sh - 8], 20, outline=(120, 200, 220, 120), width=2)
    # barcode glyph inside window + scan line
    widths = [5, 2, 3, 6, 2, 4, 2, 5, 3, 2, 6, 3]
    u = sw * 0.56 / (sum(widths) + len(widths))
    bx = sx + sw * 0.22
    for bw in widths:
        b.rect([bx, sy + sh * 0.24, bx + bw * u, sy + sh * 0.76], fill=(225, 235, 240))
        bx += (bw + 1) * u
    b.line([(sx + 18, sy + sh * 0.5), (sx + sw - 18, sy + sh * 0.5)], CORAL, 5)
    # LED dots beside window
    for i in range(3):
        cx = x + w * 0.5 + (i - 1) * w * 0.13
        cy = sy + sh + h * 0.055
        b.ell([cx - 11, cy - 11, cx + 11, cy + 11], fill=AMBER)
        b.ell([cx - 20, cy - 20, cx + 20, cy + 20], outline=(255, 176, 32, 110), width=3)
    # NFC zone
    ny = y + h * 0.50
    b.rr([x + w * 0.10, ny, x + w * 0.90, ny + h * 0.20], 22,
         outline=(255, 255, 255, 90), width=2.5)
    # NFC arcs
    cx, cy = x + w * 0.30, ny + h * 0.10
    for r in (16, 30, 44):
        b.d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                start=-55, end=55, fill=accent, width=int(6 * S))
    b.ell([cx - 7, cy - 7, cx + 7, cy + 7], fill=accent)
    if label and w > 300:
        b.text((x + w * 0.44, cy), "NFC TAP ZONE", 25, True, (235, 238, 240), "lm")
    # label / ID slot (bottom zone)
    ly = y + h * 0.74
    b.rr([x + w * 0.10, ly, x + w * 0.90, ly + h * 0.13], 16, fill=(52, 56, 62))
    b.line([(x + w * 0.16, ly + h * 0.065), (x + w * 0.84, ly + h * 0.065)],
           (255, 255, 255, 80), 3)
    if label and w > 300:
        b.text((x + w / 2, ly + h * 0.065), "WAYBILL / ID SLOT", 20, True,
               (200, 205, 210), "mm")
    # logo placeholder
    if label:
        b.text((x + w / 2, y + h * 0.945), "[ DailyObjects logo — replace with official file ]",
               19, False, (170, 176, 184), "md")
    return h

def barcode(b, x, y, w, h, fg=INK):
    widths = [4, 2, 6, 2, 3, 5, 2, 2, 6, 3, 2, 4, 5, 2, 3, 6, 2, 4]
    total = sum(widths) + len(widths) - 1
    u = w / total
    cx = x
    for bw in widths:
        b.rect([cx, y, cx + bw * u, y + h], fill=fg)
        cx += (bw + 1) * u

# ================= BOARD 1 — hero + three views =================
def board1():
    b = Board()
    b.header("STACKSCAN  ·  FOUR-DOT STACK ACCESSORY", "Scan. Tap. Deliver.", "01 / 04  —  HERO & VIEWS")
    b.wrap((90, 196), "A snap-on scanning module that turns the Stack case into a pocket "
           "work tool for couriers, warehouse pickers and cross-border sellers.",
           31, 1250, fill=(70, 75, 82))
    b.chip((90, 300), "FOUR-DOT SNAP-AND-LOCK")
    b.chip((520, 300), "NO POCKET PDA NEEDED", TEAL)

    # main hero: phone + module
    px, py, pw = 440, 430, 430
    ph = draw_phone(b, px, py, pw, case=CORAL, dots=False)
    mw = pw * 0.92
    mx, my = px + (pw - mw) / 2, py + ph - mw * 1.18 - 78
    draw_module(b, mx, my, mw)
    draw_dots(b, px, py + ph, pw, r=pw * 0.045, fill=(120, 40, 24))
    b.text((px + pw / 2, py + ph + 34), "BACK — MODULE SNAPPED ON", 25, True, MUTED, "ma")

    # callouts left / right of hero
    b.callout((mx + mw * 0.5, my + 90), (90, 560), "Flip-up scan window",
              "1D / 2D imager reads barcodes and QR codes at arm's length — no aiming with the camera app.", "l", 300)
    b.callout((mx + mw * 0.72, my + mw * 1.18 * 0.66), (930, 700), "NFC tap zone",
              "Tap staff cards, smart locks and NFC parcel tags to confirm pickup and proof of delivery.", "r", 380)
    b.callout((mx + mw * 0.5, my + mw * 1.18 * 0.875), (930, 980), "Waybill / ID slot",
              "Fold-out slot keeps the shipping label, ID card or return slip flat and visible.", "r", 380)
    b.callout((px + pw * 0.8, py + ph - pw * 0.11), (930, 1240), "Four-dot anchor",
              "Locks onto the four Stack dots along the base of the case. One thumb-press releases it.", "r", 380)

    # side view
    sx, sy = 1460, 470
    b.text((sx, sy - 52), "SIDE — FLAT ON THE CASE", 25, True, MUTED)
    # phone slab
    b.rr([sx, sy, sx + 46, sy + 700], 22, fill=CORAL)
    b.rr([sx - 8, sy + 60, sx + 10, sy + 190], 8, fill=CORAL_D)   # camera bump
    # module slab (lower 55%)
    b.shadow([sx + 46, sy + 300, sx + 46 + 74, sy + 692], 30, dy=8)
    b.rr([sx + 46, sy + 300, sx + 120, sy + 692], 30, fill=CHAR)
    b.rr([sx + 96, sy + 380, sx + 120, sy + 520], 12, fill=GLASS)  # scan window edge
    for i in range(3):
        cy = sy + 560 + i * 0  # single LED row marker
    b.ell([sx + 100, sy + 545, sx + 118, sy + 563], fill=AMBER)
    b.line([(sx + 120, sy + 640), (sx + 120, sy + 720)], (255, 255, 255, 90), 3)
    # dimension: thickness
    dy = sy + 740
    b.line([(sx, dy), (sx + 120, dy)], MUTED, 2.5)
    b.line([(sx, dy - 12), (sx, dy + 12)], MUTED, 2.5)
    b.line([(sx + 120, dy - 12), (sx + 120, dy + 12)], MUTED, 2.5)
    b.text((sx + 60, dy + 22), "~ 21 mm total", 25, True, INK, "ma")
    b.wrap((sx - 10, dy + 66), "Module adds ~ 11 mm over the case back; slides into a jacket pocket.",
           25, 330, fill=(70, 75, 82))

    # stand view (small): module flipped as kickstand
    kx, ky = 1960, 470
    b.text((kx, ky - 52), "STAND MODE", 25, True, MUTED)
    b.line([(kx + 40, ky + 760), (kx + 330, ky + 760)], LGREY, 4)
    # phone leaning
    b.poly([(kx + 60, ky + 760), (kx + 190, ky + 240), (kx + 240, ky + 240), (kx + 130, ky + 760)],
           fill=CORAL)
    b.poly([(kx + 130, ky + 760), (kx + 240, ky + 240), (kx + 262, ky + 252), (kx + 168, ky + 760)],
           fill=CORAL_D)
    # kickstand leg from module hinge
    b.poly([(kx + 150, ky + 560), (kx + 320, ky + 760), (kx + 282, ky + 760), (kx + 128, ky + 590)],
           fill=CHAR)
    b.ell([kx + 128, ky + 540, kx + 172, ky + 584], fill=GREY, outline=WHITE, width=3)
    b.wrap((kx - 10, ky + 800), "The lower flap folds out as a kickstand for label photos and video calls at the packing bench.",
           25, 360, fill=(70, 75, 82))

    # bottom strip: who it's for
    by = 1420
    b.rr([90, by, W - 90, by + 118], 24, fill=PAPER, outline=LGREY, width=2)
    items = [("COURIERS", "scan, tap, go, one-handed"),
             ("WAREHOUSE PICKERS", "hands free, no shared PDA queue"),
             ("CROSS-BORDER SELLERS", "labels, returns & stock counts")]
    for i, (t, s) in enumerate(items):
        ix = 150 + i * 740
        b.ell([ix, by + 34, ix + 50, by + 84], fill=[CORAL, TEAL, BLUE][i])
        b.text((ix + 25, by + 59), str(i + 1), 28, True, WHITE, "mm")
        b.text((ix + 72, by + 30), t, 28, True, INK)
        b.text((ix + 72, by + 68), s, 25, False, MUTED)
    b.footer()
    b.save("01-hero-three-views.png")

# ================= BOARD 2 — exploded + connection =================
def board2():
    b = Board()
    b.header("STACKSCAN  ·  HOW IT CONNECTS", "Four dots. One click.", "02 / 04  —  EXPLODED & CONNECTION")
    b.wrap((90, 196), "StackScan uses the four-dot snap-and-lock interface along the base of the Stack case — "
           "the same dots, given a job: holding a scanner that earns its place on the phone all shift long.",
           31, 1500, fill=(70, 75, 82))

    # exploded stack (left)
    ex, ey, ew = 300, 470, 560
    layers = [
        ("1  ·  Stack case (iPhone)", CORAL, 300),
        ("2  ·  Four-dot anchor plate", GREY, 130),
        ("3  ·  Battery + main board", TEAL, 150),
        ("4  ·  Scan engine + NFC coil", BLUE, 150),
        ("5  ·  Outer shell · PC + TPU", CHAR, 170),
    ]
    cy = ey
    for i, (name, col, lh) in enumerate(layers):
        off = i * 26
        b.shadow([ex + off, cy, ex + off + ew, cy + lh], 34, dy=8, alpha=36)
        b.rr([ex + off, cy, ex + off + ew, cy + lh], 34, fill=col)
        if i == 0:  # camera + dots hint
            b.rr([ex + 36, cy + 30, ex + 190, cy + 184], 30, fill=CORAL_D)
            for dx, dy in [(80, 75), (80, 140), (145, 108)]:
                b.ell([ex + dx - 26, cy + dy - 26, ex + dx + 26, cy + dy + 26], fill=CHAR)
            draw_dots(b, ex, cy + lh, ew, r=20, fill=CHAR)
        if i == 1:
            for cx in dot_xs(ex + off, ew):
                b.ell([cx - 24, cy + lh / 2 - 24, cx + 24, cy + lh / 2 + 24],
                      fill=CHAR, outline=WHITE, width=3)
        if i == 2:
            b.rr([ex + off + 70, cy + 34, ex + off + 330, cy + lh - 34], 14,
                 outline=(255, 255, 255, 160), width=3)
            b.text((ex + off + 200, cy + lh / 2), "1,200 mAh", 27, True, WHITE, "mm")
            for j in range(4):
                b.rect([ex + off + 390 + j * 36, cy + 44, ex + off + 414 + j * 36, cy + lh - 44],
                       fill=(255, 255, 255, 140))
        if i == 3:
            b.rr([ex + off + 60, cy + 30, ex + off + 250, cy + lh - 30], 16, fill=GLASS)
            b.line([(ex + off + 78, cy + lh / 2), (ex + off + 232, cy + lh / 2)], CORAL, 5)
            for r in (22, 40, 58):
                b.d.arc([(ex + off + 400 - r) * S, (cy + lh / 2 - r) * S,
                         (ex + off + 400 + r) * S, (cy + lh / 2 + r) * S],
                        start=-55, end=55, fill=WHITE, width=int(6 * S))
        if i == 4:
            b.rr([ex + off + 110, cy + 26, ex + off + ew - 110, cy + 96], 18, fill=GLASS)
            b.line([(ex + off + 140, cy + 61), (ex + off + ew - 140, cy + 61)], CORAL, 5)
            b.text((ex + off + ew / 2, cy + lh - 16),
                   "[ DailyObjects logo — replace with official file ]", 19, False,
                   (170, 176, 184), "md")
        b.text((ex + off + ew + 44, cy + lh / 2), name, 29, True, INK, "lm")
        cy += lh + 34
    # assembly axis
    b.line([(ex + ew / 2 + 52, ey - 40), (ex + ew / 2 + 52, cy - 10)], MUTED, 2.5)
    b.poly([(ex + ew / 2 + 40, cy - 10), (ex + ew / 2 + 64, cy - 10), (ex + ew / 2 + 52, cy + 16)],
           fill=MUTED)

    # snap steps (right column)
    sx = 1560
    b.text((sx, 440), "SNAP ON  ·  RELEASE", 27, True, CORAL_D)
    steps = [
        ("ALIGN", "Offer the module to the base of the case; the four sockets find the four dots."),
        ("PRESS", "Push until each dot clicks into its snap-and-lock socket. A green LED confirms power + pairing."),
        ("WORK", "Scan and tap all shift. The module charges the phone's day, not the other way round."),
        ("RELEASE", "Thumb-press the side tab, tilt up, lift off. The case is a case again in two seconds."),
    ]
    sy = 500
    for i, (t, s) in enumerate(steps):
        b.rr([sx, sy, W - 90, sy + 182], 24, fill=PAPER, outline=LGREY, width=2)
        b.ell([sx + 34, sy + 34, sx + 98, sy + 98], fill=CORAL)
        b.text((sx + 66, sy + 66), str(i + 1), 34, True, WHITE, "mm")
        b.text((sx + 126, sy + 36), t, 32, True, INK)
        b.wrap((sx + 126, sy + 86), s, 26, 560, fill=(70, 75, 82))
        sy += 206
    b.rr([sx, sy + 6, W - 90, sy + 176], 24, fill=CHAR)
    b.wrap((sx + 36, sy + 34), "Why four dots, not MagSafe? A scanner takes knocks, torque and one-handed "
           "pulls. A mechanical lock holds where magnets slide — and leaves MagSafe free for charging.",
           26, 680, fill=(235, 238, 240))
    b.footer()
    b.save("02-exploded-connection.png")

# ================= BOARD 3 — storyboard =================
def panel(b, x, y, w, h, step, title):
    b.shadow([x, y, x + w, y + h], 28, dy=10, alpha=36)
    b.rr([x, y, x + w, y + h], 28, fill=PAPER, outline=LGREY, width=2)
    b.chip((x + 30, y + 28), step, CORAL, size=23)
    b.text((x + 30, y + h - 118), title[0], 33, True, INK)
    b.wrap((x + 30, y + h - 70), title[1], 26, w - 60, fill=(70, 75, 82))

def board3():
    b = Board()
    b.header("STACKSCAN  ·  A SHIFT IN FOUR MOMENTS", "Built for the last mile.", "03 / 04  —  IN USE")
    pw, ph, gap = 1065, 560, 60
    x0, y0 = 90, 250

    # Panel A: courier scans parcel
    x, y = x0, y0
    panel(b, x, y, pw, ph, "MOMENT 1 · DOORSTEP",
          ("Scan the parcel, not the screen",
           "Point the flip-up window at the label. Beep, green LED, done — gloves stay on."))
    # parcel
    b.rr([x + 90, y + 210, x + 520, y + 400], 14, fill=(196, 154, 108))
    b.line([(x + 90, y + 262), (x + 520, y + 262)], (160, 120, 78), 5)
    b.rr([x + 150, y + 282, x + 450, y + 384], 8, fill=WHITE)
    barcode(b, x + 180, y + 300, 240, 52)
    b.text((x + 180, y + 360), "SF · 7788 2041 5560", 22, True, INK)
    # phone tilted toward parcel + scan beam
    px, py = x + 640, y + 120
    b.poly([(px, py + 260), (px + 70, py), (px + 250, py + 40), (px + 180, py + 300)], fill=CORAL)
    b.poly([(px + 60, py + 190), (px + 105, py + 60), (px + 215, py + 84), (px + 170, py + 214)],
           fill=CHAR)
    b.line([(px + 105, py + 130), (x + 460, y + 320)], (255, 107, 74, 200), 6)
    b.line([(px + 120, py + 160), (x + 460, y + 345)], (255, 107, 74, 110), 4)
    b.ell([x + 438, y + 300, x + 482, y + 344], outline=CORAL, width=4)

    # Panel B: warehouse picking
    x, y = x0 + pw + gap, y0
    panel(b, x, y, pw, ph, "MOMENT 2 · WAREHOUSE",
          ("Pick, scan, confirm — hands free",
           "Shelf-edge codes read from the hip. No shared PDA queue at shift change."))
    for r in range(3):
        ry = y + 150 + r * 96
        b.line([(x + 80, ry + 74), (x + 640, ry + 74)], GREY, 6)
        for c in range(3):
            bx = x + 100 + c * 185
            b.rr([bx, ry, bx + 150, ry + 72], 8, fill=[(214, 220, 226), (196, 214, 205),
                                                       (226, 214, 196)][(r + c) % 3])
            b.rr([bx + 16, ry + 14, bx + 96, ry + 44], 4, fill=WHITE)
            barcode(b, bx + 22, ry + 20, 62, 18)
    px, py = x + 740, y + 100
    draw_phone(b, px, py, 150, case=TEAL, dots=False)
    draw_module(b, px + 6, py + 309 - 138 * 1.18 - 30, 138, label=False)
    b.line([(px + 30, py + 250), (x + 560, y + 300)], (31, 122, 109, 190), 5)
    b.chip((x + 700, y + 408), "PICK 12 / 12", TEAL, size=23)

    # Panel C: NFC tap
    x, y = x0, y0 + ph + gap
    panel(b, x, y, pw, ph, "MOMENT 3 · HANDOVER",
          ("Tap to prove it changed hands",
           "NFC reads the customer's tag or staff card — pickup and delivery signed in one tap."))
    # card
    b.rr([x + 110, y + 190, x + 500, y + 420], 26, fill=BLUE)
    b.rr([x + 150, y + 240, x + 230, y + 300], 10, fill=AMBER)
    b.text((x + 150, y + 386), "STAFF  ·  HUB 07", 26, True, WHITE)
    for r in (26, 46, 66):
        b.d.arc([(x + 420 - r) * S, (y + 270 - r) * S, (x + 420 + r) * S, (y + 270 + r) * S],
                start=-55, end=55, fill=WHITE, width=int(7 * S))
    # phone
    px, py = x + 640, y + 100
    draw_phone(b, px, py, 150, case=CHAR, dots=False)
    draw_module(b, px + 6, py + 309 - 138 * 1.18 - 30, 138, label=False)
    for r in (34, 58, 82):
        b.d.arc([(x + 560 - r) * S, (y + 300 - r) * S, (x + 560 + r) * S, (y + 300 + r) * S],
                start=-60, end=60, fill=CORAL, width=int(7 * S))
    b.chip((x + 820, y + 408), "POD SIGNED", CORAL, size=23)

    # Panel D: bench / stand + LED
    x, y = x0 + pw + gap, y0 + ph + gap
    panel(b, x, y, pw, ph, "MOMENT 4 · PACKING BENCH",
          ("Stand, light, label — one module",
           "Kickstand up for listing photos; LED fill light for dark cages and night routes."))
    b.line([(x + 70, y + 410), (x + 990, y + 410)], LGREY, 5)
    # phone on stand
    b.poly([(x + 300, y + 410), (x + 420, y + 130), (x + 540, y + 130), (x + 440, y + 410)],
           fill=GREEN_C)
    b.poly([(x + 440, y + 410), (x + 540, y + 130), (x + 572, y + 142), (x + 492, y + 410)],
           fill=(46, 110, 80))
    b.poly([(x + 452, y + 300), (x + 640, y + 410), (x + 592, y + 410), (x + 428, y + 330)],
           fill=CHAR)
    # LED glow
    for r, a in [(70, 60), (48, 90), (28, 140)]:
        b.ell([x + 470 - r, y + 205 - r, x + 470 + r, y + 205 + r], fill=(255, 200, 80, a))
    b.ell([x + 458, y + 193, x + 482, y + 217], fill=AMBER)
    # parcels + label slot card
    b.rr([x + 700, y + 290, x + 960, y + 410], 12, fill=(196, 154, 108))
    b.rr([x + 740, y + 316, x + 920, y + 392], 8, fill=WHITE)
    barcode(b, x + 762, y + 330, 130, 34)
    b.text((x + 762, y + 368), "RETURNS >", 21, True, INK)
    b.rr([x + 110, y + 320, x + 260, y + 410], 10, fill=WHITE, outline=LGREY, width=2)
    b.text((x + 128, y + 340), "ID / WAYBILL", 20, True, MUTED)
    b.line([(x + 128, y + 376), (x + 242, y + 376)], LGREY, 4)
    b.line([(x + 128, y + 394), (x + 210, y + 394)], LGREY, 4)

    b.footer("Illustrated use scenarios. Final photography to follow the same four moments.")
    b.save("03-in-use-storyboard.png")

# ================= BOARD 4 — CMF, dimensions, feasibility =================
def dim_h(b, x0, x1, y, label):
    b.line([(x0, y), (x1, y)], MUTED, 2.5)
    for x in (x0, x1):
        b.line([(x, y - 12), (x, y + 12)], MUTED, 2.5)
    b.text(((x0 + x1) / 2, y - 14), label, 26, True, INK, "md")

def dim_v(b, x, y0, y1, label):
    b.line([(x, y0), (x, y1)], MUTED, 2.5)
    for y in (y0, y1):
        b.line([(x - 12, y), (x + 12, y)], MUTED, 2.5)
    b.text((x + 20, (y0 + y1) / 2), label, 26, True, INK, "lm")

def board4():
    b = Board()
    b.header("STACKSCAN  ·  CMF, SIZE & FEASIBILITY", "Designed to be made.", "04 / 04  —  CMF & SPECS")

    # dimensioned front
    px, py, pw = 200, 300, 430
    ph = draw_phone(b, px, py, pw, case=GREY, dots=False)
    mw = pw * 0.92
    mx, my = px + (pw - mw) / 2, py + ph - mw * 1.18 - 78
    draw_module(b, mx, my, mw)
    draw_dots(b, px, py + ph, pw, r=pw * 0.045, fill=CHAR)
    dim_h(b, mx, mx + mw, py + ph + 70, "68 mm")
    dim_v(b, px + pw + 60, my, my + mw * 1.18, "80 mm")
    b.line([(px - 60, py), (px - 60, py + ph)], MUTED, 2.5)
    b.text((px - 84, py + ph / 2), "iPhone +\nStack case", 24, True, MUTED, "rm")
    b.text((px + pw / 2, py + ph + 116), "FRONT — ON CASE", 25, True, MUTED, "ma")

    # side thickness
    sx, sy = 880, 360
    b.text((sx, sy - 56), "SIDE — THICKNESS", 25, True, MUTED)
    b.rr([sx, sy, sx + 40, sy + 620], 20, fill=GREY)
    b.rr([sx + 40, sy + 250, sx + 40 + 66, sy + 612], 26, fill=CHAR)
    b.rr([sx + 84, sy + 292, sx + 106, sy + 410], 10, fill=GLASS)
    dim_h(b, sx + 40, sx + 106, sy + 668, "11 mm")
    b.wrap((sx - 6, sy + 716), "Adds ~ 11 mm over the case back; total ~ 21 mm. Target weight ~ 68 g — lighter than a second phone, far lighter than a PDA.",
           26, 400, fill=(70, 75, 82))

    # CMF swatches
    cx = 1400
    b.text((cx, 300), "COLOUR — MATCHES THE STACK RANGE", 27, True, CORAL_D)
    cols = [("Charcoal", CHAR), ("Coral", CORAL), ("Forest", GREEN_C), ("Cobalt", BLUE), ("Stone", GREY)]
    for i, (name, col) in enumerate(cols):
        x = cx + i * 172
        b.shadow([x, 356, x + 140, 556], 30, dy=8, alpha=34)
        b.rr([x, 356, x + 140, 556], 30, fill=col)
        b.rr([x + 28, 392, x + 112, 452], 14, fill=GLASS)
        b.line([(x + 40, 422), (x + 100, 422)], CORAL, 4)
        for j in range(4):
            b.ell([x + 34 + j * 26, 512, x + 48 + j * 26, 526], fill=(255, 255, 255, 130))
        b.text((x + 70, 576), name, 25, True, INK, "ma")
    b.wrap((cx, 640), "Matte soft-touch PC shell with TPU bumper edges — the same family of finishes as the Stack cases, so module and case read as one product.",
           27, 880, fill=(70, 75, 82))

    # spec table
    ty = 800
    b.text((cx, ty), "SPECIFICATION (TARGET)", 27, True, CORAL_D)
    specs = [
        ("Scan engine", "2D CMOS imager module (1D + QR), white LED aimer"),
        ("NFC", "13.56 MHz reader, ISO 14443 A/B — cards & tags"),
        ("Light", "3 × LED fill / torch, two brightness steps"),
        ("Battery", "1,200 mAh Li-Po · USB-C charge · ~ 2 shifts per charge*"),
        ("Link", "Bluetooth LE to iPhone app / courier software"),
        ("Materials", "PC + TPU overmould · tempered scan window"),
        ("Size / weight", "68 × 80 × 11 mm · ~ 68 g"),
    ]
    ty += 52
    for k, v in specs:
        b.line([(cx, ty), (W - 90, ty)], LGREY, 2)
        b.text((cx, ty + 14), k, 26, True, INK)
        b.text((cx + 250, ty + 14), v, 26, False, (70, 75, 82))
        ty += 56
    b.line([(cx, ty), (W - 90, ty)], LGREY, 2)

    # feasibility strip
    fy = 1280
    b.rr([90, fy, W - 90, fy + 250], 24, fill=CHAR)
    b.text((140, fy + 36), "FEASIBILITY — WHY THIS CAN BE BUILT", 27, True, AMBER)
    cols_text = [
        ("Off-the-shelf core", "Compact 2D scan engines and NFC reader ICs are catalogue parts used in ring scanners and payment terminals — no custom optics."),
        ("Simple mechanics", "One moulded shell, one anchor plate, one hinge flap. The four-dot interface is the only precision feature, and it already exists on the case."),
        ("Cost at volume*", "Estimated BOM ~ US$14–20 at 10k units (scan engine is the driver). Plausible retail US$49–69 — under a month of PDA rental."),
    ]
    for i, (t, s) in enumerate(cols_text):
        x = 140 + i * 740
        b.text((x, fy + 92), t, 29, True, WHITE)
        b.wrap((x, fy + 138), s, 25, 660, fill=(205, 210, 216))
    b.footer("* Battery life and cost figures are engineering estimates for concept evaluation, not quotations.")
    b.save("04-cmf-dimensions-specs.png")

if __name__ == "__main__":
    board1(); board2(); board3(); board4()
