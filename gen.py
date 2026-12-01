#!/usr/bin/env python3
"""Generate the cutest cat picture we can make with code.

Draws a ginger kitten with big sparkling eyes, blush and whiskers, sitting
with a ball of yarn in a warm, soft-lit scene. Everything is procedural
(Pillow only, no external assets). Rendered at 2x and downscaled for
smooth anti-aliased edges. Output: entry.png (1024x1024).
"""

import math
import random
from PIL import Image, ImageDraw, ImageFilter

SS = 2            # supersampling factor
W = H = 1024 * SS

random.seed(42)

# ---- palette ------------------------------------------------------------
CREAM   = (255, 236, 205)
PEACH   = (255, 214, 165)
GINGER  = (245, 166,  90)
GINGER_D = (232, 138,  60)
FUR     = (250, 188, 120)
FUR_L   = (255, 224, 178)
PINK    = (255, 168, 182)
PINK_D  = (244, 130, 150)
BROWN   = ( 90,  58,  38)
WHITE   = (255, 255, 255)
YARN    = (235,  90, 120)
YARN_D  = (205,  60,  95)

img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img, "RGBA")

# ---- warm background gradient -------------------------------------------
top = (255, 226, 178)
bot = (255, 196, 138)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)],
           fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))

# soft radial glow behind the kitten
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.18, H * 0.10, W * 0.82, H * 0.78],
           fill=(255, 244, 214, 110))
glow = glow.filter(ImageFilter.GaussianBlur(160))
img.paste(glow, (0, 0), glow)
d = ImageDraw.Draw(img, "RGBA")

# gentle bokeh dots
for _ in range(26):
    x = random.uniform(0, W)
    y = random.uniform(0, H * 0.55)
    r = random.uniform(8, 42)
    a = random.randint(18, 55)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 235, a))

# ---- floor ----------------------------------------------------------------
d.ellipse([W * 0.06, H * 0.80, W * 0.94, H * 1.02],
          fill=(244, 178, 118, 255))
d.ellipse([W * 0.06, H * 0.80, W * 0.94, H * 0.88],
          fill=(255, 214, 160, 255))

# soft shadow under the kitten
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse([W * 0.30, H * 0.855, W * 0.70, H * 0.925],
           fill=(120, 70, 40, 90))
shadow = shadow.filter(ImageFilter.GaussianBlur(18))
img.paste(shadow, (0, 0), shadow)
d = ImageDraw.Draw(img, "RGBA")


def ellipse(cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def rounded_poly(points, radius, **kw):
    """Polygon with softly rounded joins (drawn as thick polyline + discs)."""
    d.line(points + [points[0]], fill=kw.get("fill"), width=radius * 2,
           joint="curve")
    for x, y in points:
        d.ellipse([x - radius, y - radius, x + radius, y + radius],
                  fill=kw.get("fill"))


CX = W / 2

# ---- body -----------------------------------------------------------------
ellipse(CX, H * 0.760, W * 0.235, H * 0.165, fill=FUR)          # body
ellipse(CX, H * 0.790, W * 0.200, H * 0.125, fill=FUR_L)        # belly
# tabby stripes on body
for i, off in enumerate((-0.10, 0.0, 0.10)):
    d.arc([CX + W * off - W * 0.035, H * 0.665,
           CX + W * off + W * 0.035, H * 0.745],
          start=200, end=340, fill=GINGER_D, width=int(10 * SS))
# tail: a smooth tapered curve, drawn as circles along a quadratic bezier
def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])

tail_p0 = (CX + W * 0.200, H * 0.870)
tail_p1 = (CX + W * 0.335, H * 0.830)
tail_p2 = (CX + W * 0.295, H * 0.615)
for i in range(41):
    t = i / 40
    x, y = bez(tail_p0, tail_p1, tail_p2, t)
    r = W * 0.020 * (1 - 0.45 * t)          # tapers toward the tip
    d.ellipse([x - r, y - r, x + r, y + r], fill=GINGER)
for i in range(41):                          # stripe down the tail's centre
    t = i / 40
    x, y = bez(tail_p0, tail_p1, tail_p2, t)
    r = W * 0.005
    d.ellipse([x - r, y - r, x + r, y + r], fill=GINGER_D)
ellipse(CX + W * 0.295, H * 0.615, W * 0.016, H * 0.016, fill=FUR_L)

# ---- head -----------------------------------------------------------------
head_cy = H * 0.470
head_rx, head_ry = W * 0.265, H * 0.245

# ears (behind head): full rounded triangles, inner ear nested inside.
# Points are written in local coords (u = outward from the head) and
# mirrored with `side`, so both ears are true mirror images.
def ear(side):
    ex = CX + side * W * 0.170
    ey = head_cy - H * 0.185

    def P(u, v):
        return (ex + side * u, ey + v)

    outer = [P(-W * 0.075, H * 0.085),   # base, inner side
             P(-W * 0.010, -H * 0.115),  # tip
             P(W * 0.085, H * 0.065)]     # base, outer side
    rounded_poly(outer, int(20 * SS), fill=GINGER)
    inner = [P(-W * 0.042, H * 0.045),
             P(-W * 0.005, -H * 0.060),
             P(W * 0.048, H * 0.038)]
    rounded_poly(inner, int(12 * SS), fill=PINK)

ear(-1)
ear(1)

ellipse(CX, head_cy, head_rx, head_ry, fill=FUR)               # head
# lighter muzzle area
ellipse(CX, head_cy + H * 0.075, W * 0.150, H * 0.105, fill=FUR_L)
# forehead tabby stripes
for off in (-0.055, 0.0, 0.055):
    d.line([(CX + W * off, head_cy - H * 0.225),
            (CX + W * off * 0.7, head_cy - H * 0.150)],
           fill=GINGER_D, width=int(9 * SS))
# cheek stripes
for side in (-1, 1):
    d.line([(CX + side * W * 0.215, head_cy - H * 0.020),
            (CX + side * W * 0.245, head_cy + H * 0.020)],
           fill=GINGER_D, width=int(7 * SS))
    d.line([(CX + side * W * 0.215, head_cy + H * 0.030),
            (CX + side * W * 0.242, head_cy + H * 0.065)],
           fill=GINGER_D, width=int(7 * SS))

# ---- eyes (big, sparkling) ------------------------------------------------
def eye(side):
    ex = CX + side * W * 0.108
    ey = head_cy - H * 0.045
    rx, ry = W * 0.058, H * 0.075
    ellipse(ex, ey, rx, ry, fill=WHITE)
    ellipse(ex, ey, rx * 0.78, ry * 0.80, fill=(146, 96, 52))   # iris
    ellipse(ex, ey, rx * 0.52, ry * 0.55, fill=(70, 42, 26))    # pupil
    ellipse(ex - rx * 0.30, ey - ry * 0.38, rx * 0.22, ry * 0.22,
            fill=WHITE)                                          # sparkle
    ellipse(ex + rx * 0.28, ey + ry * 0.30, rx * 0.10, ry * 0.10,
            fill=(255, 255, 255, 200))                            # second glint
    # eyelashes
    for k, ang in enumerate((-35, -12, 12)):
        a = math.radians(ang - 90)
        x0 = ex + math.cos(a) * rx * 0.95
        y0 = ey + math.sin(a) * ry * 0.95
        x1 = ex + math.cos(a) * rx * 1.30
        y1 = ey + math.sin(a) * ry * 1.30
        d.line([(x0, y0), (x1, y1)], fill=BROWN, width=int(5 * SS))

eye(-1)
eye(1)

# ---- nose, mouth, blush, whiskers -----------------------------------------
# tiny pink nose (little heart-ish triangle)
nose_y = head_cy + H * 0.045
d.polygon([(CX - W * 0.026, nose_y), (CX + W * 0.026, nose_y),
           (CX, nose_y + H * 0.028)], fill=PINK_D)
ellipse(CX, nose_y + H * 0.004, W * 0.020, H * 0.010, fill=PINK)
# mouth: little "w"
d.arc([CX - W * 0.045, nose_y + H * 0.018, CX, nose_y + H * 0.075],
      start=10, end=170, fill=BROWN, width=int(6 * SS))
d.arc([CX, nose_y + H * 0.018, CX + W * 0.045, nose_y + H * 0.075],
      start=10, end=170, fill=BROWN, width=int(6 * SS))
# blush
for side in (-1, 1):
    ellipse(CX + side * W * 0.165, head_cy + H * 0.075,
            W * 0.042, H * 0.028, fill=(255, 150, 165, 150))
# whiskers
for side in (-1, 1):
    for k, dy in enumerate((-0.015, 0.025, 0.062)):
        y0 = head_cy + H * (0.045 + dy)
        x0 = CX + side * W * 0.145
        x1 = CX + side * W * (0.30 if k != 1 else 0.315)
        y1 = y0 + H * (0.012 if k == 0 else (-0.004 if k == 1 else -0.018))
        d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 220),
               width=int(4 * SS))

# ---- front paws -------------------------------------------------------------
for side in (-1, 1):
    px = CX + side * W * 0.115
    ellipse(px, H * 0.885, W * 0.062, H * 0.048, fill=FUR)
    ellipse(px, H * 0.875, W * 0.045, H * 0.032, fill=FUR_L)
    for t in (-0.5, 0.0, 0.5):
        d.line([(px + W * 0.022 * t, H * 0.905),
                (px + W * 0.022 * t, H * 0.928)],
               fill=GINGER_D, width=int(4 * SS))

# ---- yarn ball (the kitten's toy) ------------------------------------------
bx, by = CX + W * 0.315, H * 0.895
ellipse(bx, by, W * 0.085, H * 0.085, fill=YARN)
for i in range(5):
    d.arc([bx - W * 0.085 + i * 6, by - H * 0.085,
           bx + W * 0.085, by + H * 0.085 - i * 6],
          start=300, end=120, fill=YARN_D, width=int(5 * SS))
for i in range(4):
    d.arc([bx - W * 0.085, by - H * 0.085 + i * 8,
           bx + W * 0.085 - i * 6, by + H * 0.085],
          start=200, end=20, fill=(255, 140, 165), width=int(4 * SS))
ellipse(bx - W * 0.028, by - H * 0.030, W * 0.018, H * 0.012, fill=(255, 255, 255, 160))
# loose thread curling away (smooth sine curve, not a zigzag)
thread_pts = []
for i in range(41):
    t = i / 40
    x = bx - W * 0.075 - W * 0.155 * t
    y = by + H * 0.055 + H * 0.022 * math.sin(t * math.pi * 2.2) * (0.4 + 0.6 * t)
    thread_pts.append((x, y))
d.line(thread_pts, fill=YARN_D, width=int(5 * SS), joint="curve")

# ---- floating hearts + a butterfly ------------------------------------------
def heart(cx, cy, s, color):
    d.ellipse([cx - s, cy - s * 0.7, cx, cy + s * 0.3], fill=color)
    d.ellipse([cx, cy - s * 0.7, cx + s, cy + s * 0.3], fill=color)
    d.polygon([(cx - s, cy), (cx + s, cy), (cx, cy + s)], fill=color)

heart(CX - W * 0.335, H * 0.155, W * 0.028, (255, 140, 160, 230))
heart(CX + W * 0.345, H * 0.210, W * 0.020, (255, 150, 170, 210))
heart(CX + W * 0.300, H * 0.095, W * 0.016, (255, 160, 180, 200))

# butterfly top-right
bfx, bfy = CX + W * 0.330, H * 0.330
for side in (-1, 1):
    ellipse(bfx + side * W * 0.022, bfy - H * 0.012, W * 0.022, H * 0.020,
            fill=(150, 180, 255, 235))
    ellipse(bfx + side * W * 0.018, bfy + H * 0.014, W * 0.016, H * 0.014,
            fill=(190, 210, 255, 235))
ellipse(bfx, bfy, W * 0.006, H * 0.022, fill=(90, 70, 110))

# ---- downscale + save ---------------------------------------------------------
out = img.resize((1024, 1024), Image.LANCZOS)
out.save("entry.png", format="PNG", optimize=True)
print("saved entry.png")
