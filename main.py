#!/usr/bin/env python3
"""Entry for "Sum up 3 December's world news in one image" (news-image-20261203).

Draws a bold three-panel comic-style editorial of Thursday 3 December 2026's
world news to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png): a masthead
band, three high-contrast flat-colour panels with thick gutters, a halftone
texture, big legible headline type and simple icon art.

Everything is rasterised into a frame buffer with shape primitives and a
built-in 5x7 capital-letter font, then encoded as a PNG with zlib. No
third-party packages, no randomness, no network: every run writes the same
bytes.
"""
import math
import os
import struct
import zlib
from pathlib import Path

OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

W = H = 1024

# comic palette: flat, loud, high contrast
BLACK = (16, 16, 20)
YELLOW = (255, 210, 63)
RED = (226, 56, 47)
CYAN = (24, 168, 200)
CREAM = (250, 246, 236)
WHITE = (255, 255, 255)
HALFTONE = (140, 40, 30)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(col)

    def fill_rect(self, x0, y0, x1, y1, col):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.w - 1, int(x1)), min(self.h - 1, int(y1))
        if x1 < x0 or y1 < y0:
            return
        row = bytes(col) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, col, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            for ox in range(-half, t - half):
                for oy in range(-half, t - half):
                    self.px(x0 + ox, y0 + oy, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, rx, ry, col):
        for y in range(-ry, ry + 1):
            dx = int(rx * (1 - (y / ry) ** 2) ** 0.5) if ry else 0
            self.fill_rect(cx - dx, cy + y, cx + dx, cy + y, col)


def tri(c, pts, col):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    (ax, ay), (bx, by), (cx, cy) = pts
    det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
    if det == 0:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            l1 = (bx - ax) * (y - ay) - (x - ax) * (by - ay)
            l2 = (cx - bx) * (y - by) - (x - bx) * (cy - by)
            l3 = (ax - cx) * (y - cy) - (x - cx) * (ay - cy)
            if (l1 >= 0 and l2 >= 0 and l3 >= 0) or (l1 <= 0 and l2 <= 0 and l3 <= 0):
                c.px(x, y, col)


# ------------------------------------------------------------------- 5x7 font

F = {
 'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
 'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
 'D': (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
 'E': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x1F),
 'F': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x10),
 'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
 'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
 'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
 'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
 'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
 'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
 'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
 'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
 'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
 'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
 'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
 'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
 'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
 'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
 'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
 'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
 'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
 '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
 '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
 '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
 '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
 '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
 '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
 '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
 '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
 '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
 '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
 ' ': (0, 0, 0, 0, 0, 0, 0),
 '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
 ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
 ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
 '-': (0, 0, 0, 0x1F, 0, 0, 0),
 '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
 '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
 '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
 '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(c, x, y, s, scale, col):
    for ch in s.upper():
        g = F.get(ch, F['-'])
        for ry, bits in enumerate(g):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    c.fill_rect(x + rx * scale, y + ry * scale,
                                x + rx * scale + scale - 1,
                                y + ry * scale + scale - 1, col)
        x += 6 * scale


def center_text(c, cx, y, s, scale, col):
    draw_text(c, cx - text_w(s, scale) // 2, y, s, scale, col)


# --------------------------------------------------------------------- icons

def icon_dove(c, cx, cy):
    """A white dove with an olive branch - peace talks."""
    c.fill_circle(cx - 12, cy, 44, 28, WHITE)
    tri(c, [(cx + 22, cy - 8), (cx + 58, cy + 6), (cx + 24, cy + 4)], WHITE)     # beak
    tri(c, [(cx - 28, cy - 14), (cx + 18, cy - 52), (cx + 26, cy + 2)], WHITE)   # raised wing
    tri(c, [(cx - 48, cy + 4), (cx - 74, cy + 24), (cx - 34, cy + 20)], WHITE)   # tail
    c.fill_circle(cx + 10, cy - 12, 5, 5, BLACK)                                 # eye
    c.line(cx + 44, cy + 28, cx + 92, cy - 20, (34, 120, 52), 5)                 # branch
    for k, dy in ((62, 6), (76, -6), (86, 8)):
        c.fill_circle(cx + k, cy + dy, 9, 6, (34, 120, 52))


def icon_chart(c, cx, cy):
    """A rising markets line with an arrow - central-bank easing."""
    c.line(cx - 90, cy + 80, cx + 90, cy + 80, BLACK, 5)
    c.line(cx - 90, cy + 80, cx - 90, cy - 80, BLACK, 5)
    pts = [(cx - 84, cy + 62), (cx - 48, cy + 32), (cx - 18, cy + 46),
           (cx + 18, cy - 8), (cx + 46, cy - 22), (cx + 82, cy - 62)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c.line(x0, y0, x1, y1, BLACK, 7)
    tri(c, [(cx + 88, cy - 74), (cx + 52, cy - 62), (cx + 80, cy - 34)], BLACK)


def icon_storm(c, cx, cy):
    """A calm eye inside a spiral storm - the Pacific front clearing."""
    for r, t in ((96, 6), (74, 5), (52, 4)):
        steps = 26
        prev = None
        for i in range(steps + 1):
            a = math.radians(210 * i / steps)
            rad = r * (1 - i / steps) * 0.55 + r * 0.45
            x = int(cx + rad * math.cos(a))
            y = int(cy + rad * math.sin(a))
            if prev:
                c.line(prev[0], prev[1], x, y, WHITE, t)
            prev = (x, y)
    c.fill_circle(cx, cy, 20, 20, YELLOW)
    c.fill_circle(cx, cy, 9, 9, BLACK)


def halftone(c, x0, y0, x1, y1, col, gap, r):
    """A comic halftone dot patch."""
    y = y0
    row = 0
    while y <= y1:
        x = x0 + (gap // 2 if row % 2 else 0)
        while x <= x1:
            c.fill_circle(x, y, r, r, col)
            x += gap
        y += gap
        row += 1


# ------------------------------------------------------------------- compose

def panel(c, x0, y0, x1, y1, bg):
    c.fill_rect(x0, y0, x1, y1, bg)
    for t in range(10):
        c.fill_rect(x0 + t, y0 + t, x1 - t, y0 + t, BLACK)
        c.fill_rect(x0 + t, y1 - t, x1 - t, y1 - t, BLACK)
        c.fill_rect(x0 + t, y0 + t, x0 + t, y1 - t, BLACK)
        c.fill_rect(x1 - t, y0 + t, x1 - t, y1 - t, BLACK)


def badge(c, cx, cy, label):
    c.fill_circle(cx, cy, 52, 52, BLACK)
    c.fill_circle(cx, cy, 44, 44, WHITE)
    center_text(c, cx, cy - 20, label, 5, BLACK)


def render():
    c = Canvas(W, H, BLACK)

    # masthead band
    c.fill_rect(24, 24, W - 24, 118, YELLOW)
    draw_text(c, 44, 34, "THE WORLD", 8, BLACK)
    draw_text(c, 44, 96, "3 DECEMBER 2026", 3, BLACK)
    halftone(c, 560, 32, 750, 108, BLACK, 22, 6)
    draw_text(c, W - 44 - text_w("3 FRAMES", 4), 40, "3 FRAMES", 4, RED)

    panels = [
        (140, RED, "01", "CEASEFIRE TALKS", "DELEGATES HOLD THE TRUCE", "DAY THREE OF QUIET PEACE", icon_dove),
        (406, YELLOW, "02", "RATES CUT AGAIN", "CENTRAL BANKS EASING", "MARKETS JUMP, WAGES CREEP", icon_chart),
        (672, CYAN, "03", "PACIFIC STORM CALMS", "SHIPPING LANES REOPEN", "THE WEEK'S FRONT CLEARS OUT", icon_storm),
    ]
    for y0, bg, num, head, sub, line, icon in panels:
        y1 = y0 + 250
        panel(c, 24, y0, W - 24, y1, bg)
        halftone(c, 40, y0 + 14, 200, y1 - 14, BLACK, 20, 5)
        badge(c, 120, (y0 + y1) // 2, num)
        draw_text(c, 210, y0 + 40, head, 6, BLACK)
        draw_text(c, 210, y0 + 120, sub, 4, BLACK)
        draw_text(c, 210, y0 + 176, line, 3, BLACK if bg == YELLOW else WHITE)
        icon(c, 880, y0 + 125)

    # footer
    draw_text(c, 44, 960, "SELECTED FRAMES FROM THURSDAY'S WIRES", 3, YELLOW)
    draw_text(c, 44, 990, "DRAWN IN CODE. NO PHOTOGRAPHY, NO RANDOMNESS.", 3, CREAM)

    OUT.mkdir(parents=True, exist_ok=True)
    raw = b"".join(b"\x00" + bytes(c.buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    (OUT / "entry.png").write_bytes(png)


if __name__ == "__main__":
    render()
