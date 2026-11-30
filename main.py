#!/usr/bin/env python3
"""World News - Sunday, 29 November 2026, in one image.

Draws a 1024x1024 newspaper front page with the day's world news, using
only the Python standard library, and writes it to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png). Deterministic: no network, no time,
no randomness, so repeated runs write identical bytes.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (31, 78, 121)
TEAL = (14, 110, 105)
GOLD = (170, 128, 30)
GREY = (105, 102, 96)
PALE = (226, 219, 202)
LIGHT = (238, 232, 216)
WHITE = (255, 255, 255)
DARKBLUE = (23, 54, 86)
SKY = (133, 178, 205)
SEA = (46, 111, 143)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        i = (yy * self.w + xx) * 3
                        self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, length, color, thick=1):
        self.rect(x, y, length, thick, color)

    def vline(self, x, y, length, color, thick=1):
        self.rect(x, y, thick, length, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - thick // 2, y0 - thick // 2, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=1):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d2 <= (r + thick) ** 2:
                    self.put(xx, yy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.put(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        top = min(y0, y1, y2)
        bottom = max(y0, y1, y2)
        for yy in range(top, bottom + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or (yy == bottom and yy == max(ay, by)):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.put(xx, yy, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                # lowercase renders as its capital: the font is caps-only
                glyph = FONT.get(ch.upper(), FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def paragraph(self, text, x, y, scale, color, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(text, scale, max_width):
            self.text(line, x, y, scale, color)
            y += leading
        return y

    def save_png(self, path):
        raw = bytearray()
        for yy in range(self.h):
            raw.append(0)
            start = yy * self.w * 3
            raw.extend(self.px[start:start + self.w * 3])
        data = zlib.compress(bytes(raw), 9)

        def chunk(kind, payload):
            out = struct.pack(">I", len(payload)) + kind + payload
            out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", ihdr)
        png += chunk(b"IDAT", data)
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# ---- small pictograms, drawn with the same primitives ----

def icon_tanker(c, x, y):
    c.rect(x, y + 52, 84, 10, SEA)
    c.rect(x, y + 64, 84, 8, SKY)
    c.rect(x + 8, y + 30, 66, 22, DARKBLUE)
    c.triangle(x + 74, y + 30, x + 84, y + 40, x + 74, y + 52, DARKBLUE)
    c.rect(x + 14, y + 18, 14, 12, RED)
    c.rect(x + 32, y + 18, 14, 12, GOLD)
    c.rect(x + 50, y + 18, 14, 12, WHITE)
    c.rect(x + 62, y + 6, 6, 12, INK)
    c.rect(x + 60, y + 2, 10, 5, INK)
    c.hline(x + 2, y + 74, 80, WHITE, 2)
    c.hline(x + 10, y + 80, 64, WHITE, 2)


def icon_troops(c, x, y):
    c.vline(x + 16, y + 6, 52, INK, 3)
    c.vline(x + 62, y + 6, 52, INK, 3)
    c.rect(x + 18, y + 8, 30, 20, (0, 118, 60))
    c.circle(x + 26, y + 18, 5, WHITE)
    c.circle(x + 28, y + 18, 4, (0, 118, 60))
    c.rect(x + 64, y + 8, 30, 20, (0, 118, 60))
    c.rect(x + 64, y + 8, 8, 20, WHITE)
    c.circle(x + 30, y + 66, 14, BLUE)
    c.rect(x + 14, y + 66, 32, 6, BLUE)
    c.circle(x + 62, y + 66, 14, TEAL)
    c.rect(x + 46, y + 66, 32, 6, TEAL)


def icon_drone(c, x, y):
    c.line(x + 22, y + 22, x + 62, y + 62, INK, 3)
    c.line(x + 62, y + 22, x + 22, y + 62, INK, 3)
    c.circle(x + 18, y + 18, 9, GREY)
    c.circle(x + 66, y + 18, 9, GREY)
    c.circle(x + 18, y + 66, 9, GREY)
    c.circle(x + 66, y + 66, 9, GREY)
    c.hline(x + 6, y + 18, 24, INK, 2)
    c.hline(x + 60, y + 18, 24, INK, 2)
    c.hline(x + 6, y + 66, 24, INK, 2)
    c.hline(x + 60, y + 66, 24, INK, 2)
    c.ellipse(x + 42, y + 42, 18, 12, RED)
    c.circle(x + 42, y + 42, 4, WHITE)


def icon_atom(c, x, y):
    c.ring(x + 42, y + 42, 30, BLUE, 2)
    c.ellipse(x + 42, y + 42, 32, 12, BLUE)
    c.ellipse(x + 42, y + 42, 12, 32, BLUE)
    c.circle(x + 42, y + 42, 8, RED)
    c.circle(x + 42, y + 42, 3, WHITE)


def icon_flood(c, x, y):
    c.line(x + 14, y + 6, x + 8, y + 22, BLUE, 3)
    c.line(x + 34, y + 2, x + 28, y + 18, BLUE, 3)
    c.line(x + 54, y + 6, x + 48, y + 22, BLUE, 3)
    c.line(x + 72, y + 2, x + 66, y + 18, BLUE, 3)
    c.triangle(x + 22, y + 34, x + 42, y + 22, x + 62, y + 34, RED)
    c.rect(x + 26, y + 34, 32, 20, GOLD)
    c.rect(x + 38, y + 42, 8, 12, INK)
    c.rect(x, y + 58, 84, 8, SEA)
    c.rect(x, y + 70, 84, 8, SKY)
    c.hline(x + 6, y + 80, 72, WHITE, 2)


def icon_vaccine(c, x, y):
    c.rect(x + 36, y + 4, 12, 14, GREY)
    c.triangle(x + 30, y + 18, x + 54, y + 18, x + 66, y + 52, TEAL)
    c.triangle(x + 30, y + 18, x + 66, y + 52, x + 18, y + 52, TEAL)
    c.rect(x + 24, y + 52, 36, 10, TEAL)
    c.rect(x + 30, y + 40, 24, 12, WHITE)
    c.circle(x + 34, y + 30, 3, WHITE)
    c.circle(x + 48, y + 26, 2, WHITE)
    c.line(x + 60, y + 62, x + 78, y + 80, INK, 3)
    c.rect(x + 48, y + 56, 16, 8, RED)


def hemicycle(c, cx, cy):
    """Rows of dots in the colours of Spain's Congress, by seat share."""
    seats = [(BLUE, 133), (RED, 115), (GOLD, 52), (GREY, 50)]
    total = 350
    dots = []
    for radius, step in ((96, 11), (74, 13), (52, 16)):
        angle = 200
        while angle <= 340:
            rad = math.radians(angle)
            dots.append((cx + int(radius * math.cos(rad)),
                         cy + int(radius * 0.62 * math.sin(rad))))
            angle += step
    # dots are ordered outer row first, left to right; colour by seat share
    per = [round(n * len(dots) / total) for _, n in seats]
    idx = 0
    for ci, (color, count) in enumerate(zip([s[0] for s in seats], per)):
        for _ in range(count):
            if idx >= len(dots):
                break
            dx, dy = dots[idx]
            c.circle(dx, dy, 5, color)
            idx += 1


STORIES = [
    ("STRAIT OF HORMUZ", "THIRD TANKER HIT BY MINE",
     "Iran's Guards say a third tanker hit a mine near the Strait of Hormuz. "
     "Monitors count 17 tankers struck since 1 November.", icon_tanker),
    ("SAUDI ARABIA", "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "Pakistan sends troops to defend Saudi Arabia against Houthi attacks, "
     "the first deployment under its new defence pact.", icon_troops),
    ("UKRAINE", "SECOND NIGHT OF 1,000 DRONES",
     "Russia says it downed 1,017 Ukrainian drones for a second straight "
     "night. Strikes on both sides kill at least four.", icon_drone),
    ("TAIWAN", "TAIWAN VOTES NUCLEAR BACK",
     "Voters back scrapping the 'nuclear-free homeland' policy and reopening "
     "the door to nuclear power, as China calls for reunification.", icon_atom),
    ("CLIMATE", "EL NINO RAINS FLOOD THE ANDES COAST",
     "Heavy El Nino rains flood cities in Peru and Ecuador. 34 people are "
     "reported dead in Ecuador.", icon_flood),
    ("HEALTH", "FIRST MRNA EBOLA TRIAL IN AFRICA",
     "Uganda starts Africa's first trial of an mRNA vaccine against the "
     "Bundibugyo strain of Ebola.", icon_vaccine),
]

ALSO_TODAY = (
    "Netanyahu's unity offer collapses as Eisenkot rejects a rotating premiership. "
    "Myanmar strikes kill nearly 50. Swiss voters ease arms-export rules. "
    "Measles deaths hit a historic low, the WHO says. "
    "Amazon workers strike in 20 countries."
)


def build():
    c = Canvas(W, H, PAPER)
    # frame
    c.rect(14, 14, 996, 3, INK)
    c.rect(14, 1007, 996, 3, INK)
    c.rect(14, 14, 3, 996, INK)
    c.rect(1007, 14, 3, 996, INK)

    # masthead
    c.text_center("THE WORLD TODAY", 512, 42, 8, INK)
    c.hline(34, 108, 956, INK, 3)
    c.text("SUNDAY, 29 NOVEMBER 2026", 34, 120, 2, RED)
    right = "ONE DAY - ONE PAGE"
    c.text(right, 990 - text_width(right, 2), 120, 2, INK)
    c.hline(34, 142, 956, INK, 2)

    # lead story: Spain
    c.text("SPAIN DECIDES", 34, 158, 2, RED)
    c.text("SPAIN SWINGS RIGHT", 34, 182, 5, INK)
    c.paragraph(
        "Pedro Sanchez concedes as the People's Party (133 seats) and "
        "Vox (52) win a governing majority in the snap election, ending "
        "eight years of Socialist rule.",
        34, 232, 2, INK, 600, leading=17)
    # seat bar: PP 133, PSOE 115, Vox 52, others 50 of 350
    bx, bw, by = 34, 600, 296
    segments = [(BLUE, 133), (RED, 115), (GOLD, 52), (GREY, 50)]
    xx = bx
    for color, n in segments:
        segw = int(round(bw * n / 350))
        c.rect(xx, by, segw, 16, color)
        xx += segw
    # thin outline around the bar
    c.hline(bx, by, bw, INK, 1)
    c.hline(bx, by + 15, bw, INK, 1)
    c.vline(bx, by, 16, INK, 1)
    c.vline(bx + bw - 1, by, 16, INK, 1)
    legend = [(BLUE, "PP 133"), (RED, "PSOE 115"), (GOLD, "VOX 52"), (GREY, "OTHERS 50")]
    lx = 34
    for color, label in legend:
        c.rect(lx, 322, 12, 12, color)
        c.text(label, lx + 16, 320, 2, INK)
        lx += 16 + text_width(label, 2) + 26

    # lead illustration: hemicycle of the Congress
    c.rect(660, 158, 330, 178, LIGHT)
    c.rect(660, 158, 330, 2, INK)
    c.rect(660, 334, 330, 2, INK)
    c.rect(660, 158, 2, 178, INK)
    c.rect(988, 158, 2, 178, INK)
    hemicycle(c, 825, 300)
    c.text_center("350 SEATS IN CONGRESS", 825, 318, 2, GREY)

    c.hline(34, 352, 956, INK, 3)

    # story grid: 2 columns x 3 rows
    px = [34, 530]
    py = [368, 542, 716]
    for i, (kicker, head, body, icon) in enumerate(STORIES):
        x = px[i % 2]
        y = py[i // 2]
        c.rect(x, y, 460, 164, WHITE)
        c.rect(x, y, 460, 1, GREY)
        c.rect(x, y + 163, 460, 1, GREY)
        c.rect(x, y, 1, 164, GREY)
        c.rect(x + 459, y, 1, 164, GREY)
        icon(c, x + 10, y + 10)
        c.text(kicker, x + 104, y + 12, 2, RED)
        lines = wrap_text(head, 2, 346)
        hy = y + 34
        for line in lines[:2]:
            c.text(line, x + 104, hy, 2, INK)
            hy += 18
        by2 = y + 102
        for line in wrap_text(body, 2, 440)[:4]:
            c.text(line, x + 10, by2, 2, INK)
            by2 += 15

    # footer: also today
    c.hline(34, 896, 956, INK, 3)
    c.text("ALSO TODAY", 34, 910, 2, RED)
    c.paragraph(ALSO_TODAY, 34, 930, 2, INK, 956, leading=16)
    c.text("EVENTS REPORTED SUNDAY 29 NOVEMBER 2026 - AP - REUTERS - BBC - "
           "AL JAZEERA - AFP", 34, 984, 2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = build().save_png(path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
