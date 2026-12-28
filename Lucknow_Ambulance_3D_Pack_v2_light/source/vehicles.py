"""All vehicles. Front = +Z, wheels are separate nodes (spin on local X)."""
import math
from lib import Model

BLACK, WHITE, TYRE, RIM = "#15161a", "#f2f3f0", "#1d1e22", "#c3c7cd"
GLASS, GLASS_HI, DARK = "#1d3550", "#5f8fb8", "#2b2d33"
RED, BLUE, AMBER, HEAD, YELLOW = "#d4252c", "#1558c0", "#ffab19", "#fff3c4", "#f5c518"

def section(z, hw, y0, y1, rt, rb=0.04, taper=0.0):
    """Rounded-rectangle cross-section in the XY plane (top may taper in)."""
    pts = []
    for cx, cy, r, a0 in ((hw-taper-rt, y1-rt, rt, 0), (-(hw-taper-rt), y1-rt, rt, 90),
                          (-(hw-rb), y0+rb, rb, 180), (hw-rb, y0+rb, rb, 270)):
        for i in range(6):
            a = math.radians(a0+i*18)
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a), z))
    return pts

def wheel(m, tag, x, z, r, w=0.24, rim=RIM, tread=0, seg=22):
    m.part(f"Wheel_{tag}", (x, r, z))
    side = 1 if x >= 0 else -1
    R = r*0.94 if tread else r
    h = w/2
    m.lathe_x(x, r, z, [(-h*0.8, R*0.64), (-h, R*0.76), (-h, R*0.90), (-h*0.72, R), (h*0.72, R), (h, R*0.90), (h, R*0.76), (h*0.8, R*0.64)], TYRE, seg)
    if not tread:
        m.torus(x, r, z, R, r*0.012, "#0e0f12", axis="x", seg=seg, side=4)
    o = x+side*h
    m.torus(o, r, z, r*0.60, r*0.035, rim, axis="x", seg=seg, side=5)
    m.cyl(o-side*0.015, r, z, r*0.57, 0.02, "#55585f", axis="x", seg=24)
    for i in range(6):
        a = i*math.pi/3
        m.tube([(o+side*0.012, r+math.sin(a)*r*0.12, z+math.cos(a)*r*0.12),
                (o+side*0.006, r+math.sin(a)*r*0.57, z+math.cos(a)*r*0.57)], [r*0.085, r*0.055], rim, seg=6)
        m.cyl(o+side*0.036, r+math.sin(a+0.5)*r*0.14, z+math.cos(a+0.5)*r*0.14, r*0.032, 0.024, "#e4e6ea", axis="x", seg=8)
    m.lathe_x(o, r, z, [(0, r*0.22), (side*0.035, r*0.17), (side*0.055, r*0.07)], rim, 16)
    for i in range(tread):
        a = i*2*math.pi/tread
        m.box(x, r+math.sin(a)*r*0.94, z+math.cos(a)*r*0.94, w*0.98, r*0.13, r*0.15, TYRE, r=(-math.degrees(a)+90, 0, 0))
    m.part("Body")

def wheels(m, hw, zf, zr, r, **kw):
    for tag, x, z in (("FL", hw, zf), ("FR", -hw, zf), ("RL", hw, zr), ("RR", -hw, zr)):
        wheel(m, tag, x, z, r, **kw)

def arches(m, hw, zs, r, color):
    for side in (-1, 1):
        for z in zs:
            for i in range(9):
                a = math.radians(10+i*20)
                m.box(side*(hw+0.015), r+math.sin(a)*r*1.17, z+math.cos(a)*r*1.17, 0.07, r*0.16, r*0.44, color,
                      r=(-math.degrees(a)+90, 0, 0))

def lightbar(m, y, z, w, a=RED, b=BLUE):
    m.part("LightBar", (0, y, z))
    m.box(0, y, z, w*1.02, 0.05, 0.26, DARK)
    n = 6
    for i in range(n):
        x = -w/2+w/n*(i+.5)
        c = a if i < 2 else (b if i > 3 else WHITE)
        m.box(x, y+0.085, z, w/n*0.94, 0.12, 0.22, c, glow=c != WHITE)
    m.part("Body")

def plate(m, z, y, face, txt="UP 32 GM 0108", bg=YELLOW):
    m.box(0, y, z, 0.5, 0.15, 0.03, BLACK)
    m.text(0, y, z+(0.018 if face == "+z" else -0.018), 0.46, 0.12, txt, face=face, fg=BLACK, bg=bg)

def star(m, x, y, z, s, face, color=BLUE):
    """Six-arm medical star (used in place of the legally protected red cross)."""
    for ang in (0, 60, 120):
        if face in ("+x", "-x"):
            m.box(x, y, z, 0.012+ang*0.00001, s, s*0.27, color, r=(ang, 0, 0), b=0)
        else:
            m.box(x, y, z, s*0.27, s, 0.012+ang*0.00001, color, r=(0, 0, ang), b=0)

def van(name, body=WHITE, s1=RED, s2=RED, side_text=("AMBULANCE", "108"), front="AMBULANCE",
        kind="std", checker=False, hindi=False):
    m = Model(name)
    W, hw = 2.0, 1.0
    r = 0.40
    # chassis, lofted cab/bonnet, panelled patient cabin with a real door opening
    m.box(0, 0.50, -0.05, W*0.80, 0.18, 4.50, DARK)
    cab = [(0.70, 1.0, 0.57, 2.30, .17, .03), (1.05, 1.0, 0.57, 2.28, .17, .02), (1.20, 1.0, 0.57, 2.16, .16, .02),
           (1.52, .99, 0.57, 1.44, .09, .01), (1.90, .975, 0.57, 1.33, .13, 0), (2.18, .95, 0.60, 1.20, .14, 0),
           (2.28, .90, 0.66, 1.08, .12, 0)]
    m.loft([section(z, hw_, y0, y1, rt, 0.07, tp) for z, hw_, y0, y1, rt, tp in cab], body)
    m.box(0, 0.62, -0.85, 1.94, 0.09, 3.10, "#8d9298", b=0.01)                        # floor
    m.box(0.965, 1.37, -0.83, 0.07, 1.62, 3.10, body, b=0.015)                        # +x wall
    m.box(-0.965, 1.37, -1.585, 0.07, 1.62, 1.59, body, b=0.015)                      # -x wall behind door
    m.box(-0.965, 1.37, 0.485, 0.07, 1.62, 0.47, body, b=0.015)                       # -x wall ahead of door
    m.box(-0.965, 2.10, -0.265, 0.07, 0.17, 1.05, body, b=0.015)                      # lintel
    m.box(-0.965, 0.60, -0.265, 0.07, 0.10, 1.05, DARK)                               # sill
    m.box(0, 1.37, -2.34, 1.90, 1.62, 0.09, body, b=0.02)                             # rear wall
    m.loft([section(z, 1.0, 2.14, 2.31, .14, 0.02, .02) for z in (-2.39, -2.34, 0.72)],  body)
    # interior seen through the open door
    m.box(0.55, 0.92, -0.55, 0.55, 0.14, 1.75, "#2f6fc4")
    m.box(0.55, 1.04, 0.22, 0.45, 0.1, 0.32, WHITE)
    m.box(0.55, 0.76, -0.55, 0.45, 0.18, 1.6, "#aeb4bd")
    m.box(0.88, 1.65, -0.9, 0.10, 0.45, 0.8, "#dde0e2")
    m.box(0.82, 1.70, -0.75, 0.03, 0.2, 0.28, "#1d3550")
    m.box(0.824, 1.70, -0.80, 0.02, 0.012, 0.16, "#37e06a", glow=True)
    m.cyl(0.78, 1.10, 0.55, 0.11, 0.8, "#1e9a5a")
    m.box(-0.55, 0.92, -1.75, 0.55, 0.35, 0.8, "#2f6fc4")
    m.box(0, 1.45, 0.69, 1.86, 1.45, 0.06, "#dde0e2")
    # sliding patient door (separate node: animate or move -Z to open)
    m.part("Door_Side", (-1.0, 0.65, 0.26))
    m.box(-1.005, 1.335, -0.265, 0.055, 1.37, 1.03, body, b=0.02)
    m.box(-1.036, 1.76, -0.265, 0.012, 0.56, 0.80, DARK, b=0.004)
    m.box(-1.042, 1.76, -0.265, 0.008, 0.49, 0.73, GLASS, b=0.002)
    m.box(-1.048, 1.82, -0.12, 0.004, 0.30, 0.06, GLASS_HI, r=(28, 0, 0))
    m.box(-1.036, 1.25, -0.265, 0.012, 0.12, 1.03, s1)
    m.text(-1.045, 0.80 if checker else 1.02, -0.265, 0.95, 0.24, side_text[0], face="-x", fg=s1, bg=body)
    m.box(-1.05, 1.36, -0.68, 0.035, 0.045, 0.17, DARK)
    for dz in (-0.515, 0.515):
        m.box(-1.02, 1.335, -0.265+dz, 0.03, 1.37, 0.012, "#4a4d55", b=0)
    m.part("Body")
    m.box(-1.012, 2.06, -0.75, 0.035, 0.035, 2.0, DARK)                                # door rail
    for i in range(7):                                             # roof ribs
        m.box(0, 2.31, -2.0+i*0.4, W*0.72, 0.025, 0.09, "#dde0e2")
    if kind == "icu":
        m.box(0, 2.44, -0.95, 1.3, 0.3, 1.5, WHITE)
        for i in range(9):
            m.box(0.66, 2.44, -1.5+i*0.13, 0.02, 0.2, 0.06, DARK)
            m.box(-0.66, 2.44, -1.5+i*0.13, 0.02, 0.2, 0.06, DARK)
        for x in (-0.3, 0.3):
            m.cyl(x, 2.6, -0.6, 0.22, 0.05, "#aeb3ba")
    # windscreen
    m.box(0, 1.79, 1.39, W*0.84, 0.66, 0.035, GLASS, r=(-24, 0, 0))
    m.box(-0.45, 1.84, 1.392, 0.10, 0.44, 0.012, GLASS_HI, r=(-24, 0, -28))
    for x in (-0.42, 0.34):
        m.bar((x, 1.50, 1.54), (x+0.45, 1.62, 1.49), 0.022, BLACK)
    m.box(0, 1.46, 1.52, W*0.9, 0.06, 0.1, DARK)
    # side windows, doors, mirrors, stripes
    for side in (-1, 1):
        fx = side*(hw*0.985)
        face = "+x" if side > 0 else "-x"
        m.box(fx, 1.78, 0.66, 0.03, 0.54, 0.72, GLASS)
        m.box(fx+side*0.017, 1.84, 0.55, 0.008, 0.36, 0.07, GLASS_HI, r=(28, 0, 0))
        for z in ((-0.3, -1.05) if side > 0 else (-1.18,)):
            m.box(fx+side*0.004, 1.80, z, 0.022, 0.53, 0.69, DARK, b=0.004)
            m.box(fx+side*0.016, 1.80, z, 0.012, 0.46, 0.62, GLASS, b=0.002)
            for dz in (-0.33, 0.33):
                m.box(fx+side*0.01, 1.80, z+dz, 0.025, 0.52, 0.035, BLACK)
        for z in ((1.05, 0.24, -0.70, -1.65) if side > 0 else (1.05, 0.30, -1.65)):
            m.box(side*1.003, 1.0, z, 0.012, 0.72, 0.018, "#8d9298")
        for z in ((0.36, -0.55) if side > 0 else (0.36,)):
            m.box(side*1.02, 1.22, z, 0.035, 0.05, 0.17, DARK)
        m.box(side*1.11, 1.52, 1.2, 0.22, 0.035, 0.035, DARK)
        m.box(side*1.23, 1.58, 1.2, 0.09, 0.34, 0.2, DARK)
        m.box(side*1.23, 1.58, 1.095, 0.07, 0.29, 0.012, GLASS_HI)
        for z0, z1 in (((-2.40, 1.50),) if side > 0 else ((-2.40, -0.80), (0.27, 1.50))):
            m.box(side*1.006, 1.25, (z0+z1)/2, 0.014, 0.12, z1-z0, s1, b=0)
        m.box(side*1.012, 0.66, -0.55, 0.014, 0.09, 3.6, s2)
        m.box(side*1.0, 0.54, -0.1, 0.06, 0.09, 1.9, DARK)          # step
        if checker:
            for i in range(6):
                for j in range(2):
                    on_door = side < 0 and 0.9-i*0.2 < 0.3
                    m.part("Door_Side" if on_door else "Body")
                    m.box(side*(1.046 if on_door else 1.016), 1.01+j*0.17, 0.9-i*0.2, 0.012, 0.165, 0.195,
                          RED if (i+j) % 2 == 0 else YELLOW, b=0)
                    m.part("Body")
        else:
            for i in range(6):
                m.box(side*1.02, 0.79+i*0.09, -1.86+i*0.085, 0.012, 0.1, 0.16, s1)
        if side > 0:
            m.text(1.026, 1.02, -0.60, 1.45, 0.30, side_text[0], face=face, fg=s1, bg=body)
        m.text(side*1.026, 1.72, -1.78, 0.6, 0.3, side_text[1], face=face, fg=s1, bg=body)
        star(m, side*1.02, 1.03, -1.62, 0.34, face)
        for z in (-2.05, -0.7, 0.55):                               # roof corner beacons
            m.box(side*0.93, 2.24, z, 0.09, 0.09, 0.16, BLUE if z < 0 else RED, glow=True)
    # front fascia
    m.box(0, 0.93, 2.29, 1.05, 0.32, 0.04, DARK)
    for i in range(4):
        m.box(0, 0.82+i*0.075, 2.315, 0.98, 0.022, 0.02, RIM)
    m.cyl(0, 0.94, 2.34, 0.085, 0.03, RIM, axis="z", seg=16)
    for side in (-1, 1):
        m.box(side*0.74, 0.97, 2.29, 0.36, 0.22, 0.06, DARK)
        m.box(side*0.74, 0.98, 2.33, 0.30, 0.16, 0.035, HEAD, glow=True)
        m.box(side*0.90, 0.80, 2.29, 0.14, 0.09, 0.05, AMBER, glow=True)
        m.box(side*0.62, 0.56, 2.37, 0.18, 0.09, 0.03, HEAD)
    m.box(0, 0.62, 2.28, 2.04, 0.26, 0.18, DARK, b=0.05)
    plate(m, 2.385, 0.66, "+z")
    m.text(0, 1.31, 2.20, 1.15, 0.18, front, face="+z", fg=s1, bg=body, mirror=True)
    # rear
    zb = -2.40
    m.box(0, 1.35, zb-0.005, 0.02, 1.55, 0.012, "#8d9298")
    for side in (-1, 1):
        m.box(side*0.42, 1.78, zb, 0.66, 0.54, 0.03, GLASS)
        m.box(side*0.10, 1.30, zb-0.03, 0.14, 0.045, 0.04, DARK)
        for y, c in ((1.22, RED), (1.04, AMBER), (0.86, WHITE)):
            m.box(side*0.90, y, zb-0.01, 0.13, 0.17, 0.06, c, glow=c != WHITE)
        for y in (0.9, 1.5, 2.0):
            m.box(side*0.985, y, zb, 0.04, 0.1, 0.05, RIM)
    m.text(0, 1.08, zb-0.03, 1.4, 0.24, front, face="-z", fg=s1, bg=body)
    m.text(0.55, 0.82, zb-0.03, 0.44, 0.17, "108", face="-z", fg=s1, bg=body)
    star(m, -0.55, 0.82, zb-0.02, 0.24, "-z")
    m.box(0, 0.57, zb-0.03, 2.02, 0.2, 0.2, DARK, b=0.05)
    m.box(0, 0.45, zb-0.14, 1.0, 0.05, 0.18, RIM)
    plate(m, zb-0.145, 0.59, "-z")
    wheels(m, 0.93, 1.55, -1.45, r)
    arches(m, 0.99, (1.55, -1.45), r, DARK)
    lightbar(m, 2.34, 0.62, 1.55)
    for side in (-1, 1):                                                              # panel gaps, drip rails, mud flaps
        m.box(side*0.93, 2.155, -0.80, 0.03, 0.025, 3.1, "#8d9298", b=0)
        m.box(side*0.93, 0.34, -1.93, 0.30, 0.34, 0.035, DARK)
        for y, z in ((0.85, -2.0), (0.85, 0.95)):
            m.box(side*1.006, y, z, 0.01, 0.16, 0.22, "#c9ccd1")
        m.tube([(side*0.96, 1.45, 1.52), (side*0.90, 2.12, 1.20)], 0.035, DARK, seg=8)
    m.cyl(0.6, 2.42, 0.2, 0.012, 0.24, DARK, seg=8)
    if hindi:
        for side in (-1, 1):
            m.text(side*1.008, 2.02, 0.45, 0.42, 0.17, "एम्बुलेंस", face="+x" if side > 0 else "-x", fg=s1, bg=body)
    if kind == "game":                                              # rear nitro rockets
        for x in (-0.55, 0.55):
            m.cyl(x, 0.40, -2.50, 0.11, 0.35, RIM, axis="z")
            m.cyl(x, 0.40, -2.69, 0.125, 0.06, DARK, axis="z")
            m.cyl(x, 0.40, -2.87, 0.0, 0.34, "#4fd8ff", axis="z", r2=0.09, glow=True)
    m.normalize(length=5.0)
    return m

def offroad(name, body, side_lines, police=False, rim=RIM, extra="snorkel"):
    m = Model(name)
    r = 0.52
    m.box(0, 0.72, 0, 1.55, 0.2, 4.3, DARK)
    m.box(0, 1.12, -0.15, 2.0, 0.62, 4.1, body, b=0.07)
    m.box(0, 1.50, 1.45, 1.82, 0.26, 1.12, body, b=0.07)
    m.box(0, 1.90, 0.45, 1.86, 0.82, 1.05, body, b=0.09)            # cab
    m.box(0, 1.98, -1.20, 2.02, 1.12, 2.12, body, b=0.08)           # medical box
    m.box(0, 1.94, 0.985, 1.62, 0.54, 0.04, GLASS)
    m.box(-0.38, 1.98, 1.012, 0.09, 0.40, 0.01, GLASS_HI, r=(0, 0, -28))
    for x in (-0.45, 0.25):
        m.bar((x, 1.71, 1.03), (x+0.4, 1.8, 1.03), 0.022, BLACK)
    for side in (-1, 1):
        face = "+x" if side > 0 else "-x"
        m.box(side*0.935, 1.96, 0.52, 0.03, 0.48, 0.72, GLASS)
        m.box(side*1.015, 1.2, 0.55, 0.012, 0.6, 0.018, "#444850")
        m.box(side*1.02, 1.36, 0.25, 0.035, 0.06, 0.17, DARK)
        m.box(side*1.05, 1.9, 1.02, 0.22, 0.035, 0.035, DARK)
        m.box(side*1.19, 1.92, 1.02, 0.09, 0.3, 0.17, DARK)
        m.box(side*1.02, 0.70, -0.05, 0.26, 0.07, 1.55, DARK)
        for i in range(8):
            m.box(side*1.03, 0.745, -0.7+i*0.19, 0.2, 0.02, 0.07, "#555a62")
        m.text(side*1.022, 2.18, -1.15, 1.55, 0.34, side_lines[0], face=face, fg=WHITE, bg=body)
        m.text(side*1.022, 1.76, -1.15, 1.55, 0.28, side_lines[1], face=face, fg=WHITE, bg=body)
        m.box(side*1.016, 1.42, -0.9, 0.012, 0.09, 2.55, WHITE if not police else BLUE)
        if police:
            m.box(side*1.016, 1.31, -0.9, 0.012, 0.09, 2.55, RED)
        else:
            for i in range(4):
                m.box(side*1.026, 1.2+0.0*i, -1.55-i*0.14, 0.012, 0.28, 0.06, WHITE, r=(35, 0, 0))
        for z in (-2.05, -0.3):
            m.box(side*0.93, 2.53, z, 0.1, 0.1, 0.18, BLUE, glow=True)
        # front lights & rear lights
        m.cyl(side*0.68, 1.30, 1.985, 0.15, 0.08, DARK, axis="z")
        m.cyl(side*0.68, 1.30, 2.03, 0.11, 0.03, HEAD, axis="z", glow=True)
        m.box(side*0.90, 1.30, 1.96, 0.12, 0.1, 0.05, AMBER, glow=True)
        m.box(side*0.88, 1.22, -2.21, 0.14, 0.32, 0.05, RED, glow=True)
        # bull bar
        m.bar((side*0.55, 0.75, 2.28), (side*0.55, 1.45, 2.18), 0.08, DARK)
        m.cyl(side*0.32, 0.98, 2.33, 0.11, 0.07, DARK, axis="z")
        m.cyl(side*0.32, 0.98, 2.37, 0.085, 0.03, HEAD, axis="z", glow=True)
    m.box(0, 1.22, 1.99, 0.85, 0.42, 0.05, DARK)
    for i in range(7):
        m.box(-0.33+i*0.11, 1.22, 2.02, 0.04, 0.36, 0.02, RIM)
    m.box(0, 0.86, 2.14, 2.05, 0.26, 0.26, DARK)
    m.cyl(0, 1.45, 2.19, 0.045, 1.2, DARK, axis="x", seg=10)
    m.box(0, 0.86, -2.30, 2.05, 0.24, 0.22, DARK)
    plate(m, 2.285, 0.86, "+z")
    plate(m, -2.425, 0.86, "-z")
    m.box(0, 2.05, -2.265, 0.02, 0.95, 0.012, DARK)
    for side in (-1, 1):
        m.box(side*0.45, 2.22, -2.265, 0.6, 0.42, 0.025, GLASS)
    m.text(0, 1.70, -2.285, 1.4, 0.24, "पुलिस POLICE" if police else "AMBULANCE", face="-z", fg=WHITE, bg=body)
    if extra == "snorkel":
        m.cyl(-1.02, 1.75, 1.12, 0.06, 0.95, DARK, seg=10)
        m.box(-1.02, 2.28, 1.16, 0.15, 0.17, 0.2, DARK)
    # roof rack and lamps
    for x in (-0.85, 0.85):
        m.cyl(x, 2.66, -1.2, 0.035, 2.0, DARK, axis="z", seg=8)
        for z in (-2.1, -1.5, -0.8, -0.3):
            m.cyl(x, 2.60, z, 0.025, 0.14, DARK, seg=8)
    for z in (-2.1, -1.6, -1.1, -0.6, -0.2):
        m.cyl(0, 2.66, z, 0.022, 1.7, DARK, axis="x", seg=8)
    for i in range(4):
        x = -0.54+i*0.36
        m.cyl(x, 2.45, 0.93, 0.12, 0.12, DARK, axis="z")
        m.cyl(x, 2.45, 1.0, 0.095, 0.03, HEAD, axis="z", glow=True)
    lightbar(m, 2.34, 0.45, 1.25)
    wheels(m, 1.03, 1.45, -1.40, r, w=0.36, rim=rim, tread=18)
    arches(m, 1.03, (1.45, -1.40), r, DARK)
    m.part("Spare", (0, 1.3, -2.4))
    m.torus(0.55, 1.35, -2.34, 0.27, 0.11, TYRE, seg=24, side=8)
    m.cyl(0.55, 1.35, -2.34, 0.18, 0.1, rim, axis="z")
    m.normalize(length=5.0)
    return m

def car(name, body, kind="sedan", trim=None, text=None, length=4.3):
    m = Model(name)
    m.round_min = 0.13
    r = 0.36
    lower = [(-2.12, .78, .50, .86, .10), (-2.02, .86, .42, .92, .14), (-1.3, .89, .40, .93, .12), (0.6, .89, .40, .90, .12),
             (1.5, .87, .41, .84, .13), (2.02, .83, .43, .76, .12), (2.12, .74, .50, .70, .09)]
    m.loft([section(z, hw, y0, y1, rt, 0.08, 0.02) for z, hw, y0, y1, rt in lower], body)
    m.box(0, 0.40, 0, 1.55, 0.16, 3.7, DARK)
    zc, ln = (-0.25, 2.0) if kind != "hatch" else (-0.55, 2.5)
    front, back = zc+ln*0.5, zc-ln*0.5
    cabin = [(back-0.22, .80, .93), (back+0.16, .83, 1.38), (zc, .84, 1.42), (front-0.42, .83, 1.37), (front+0.16, .82, .90)]
    m.loft([section(z, hw, 0.86, y1, min(0.14, (y1-0.86)*0.45), 0.02, 0.17*(y1-0.9)/0.5) for z, hw, y1 in cabin], GLASS)
    m.loft([section(z, 0.66, y-0.03, y+0.03, 0.028, 0.01) for z, y in
            ((back+0.14, 1.37), (zc, 1.43), (front-0.42, 1.37))], body)
    for side in (-1, 1):
        for z in (zc+ln*0.36, zc-0.02, zc-ln*0.38):
            m.box(side*0.825, 1.11, z, 0.03, 0.46, 0.09, body)
        for z in (zc+ln*0.33, zc-0.02, zc-ln*0.36):
            m.box(side*0.895, 0.66, z, 0.012, 0.4, 0.016, DARK)
        for z in (zc+0.12, zc-0.55):
            m.box(side*0.905, 0.77, z, 0.025, 0.04, 0.15, RIM)
        m.box(side*0.99, 0.98, zc+ln*0.42, 0.2, 0.12, 0.14, body)
        m.box(side*0.62, 0.72, 2.105, 0.38, 0.13, 0.04, HEAD, glow=True)
        m.box(side*0.68, 0.74, -2.105, 0.32, 0.14, 0.04, RED, glow=True)
        if trim:
            m.box(side*0.897, 0.70, 0.1, 0.012, 0.13, 3.2, trim)
        if text:
            m.text(side*0.906, 0.55, -0.15, 1.5, 0.22, text, face="+x" if side > 0 else "-x", fg=WHITE, bg=trim or BLUE)
    m.box(0, 0.62, 2.11, 0.62, 0.17, 0.03, DARK)
    for i in range(3):
        m.box(0, 0.57+i*0.05, 2.13, 0.56, 0.014, 0.012, RIM)
    for z, f in ((2.14, "+z"), (-2.14, "-z")):
        m.box(0, 0.42, z*0.985, 1.8, 0.17, 0.1, DARK)
        plate(m, z*1.015, 0.46, f, bg=WHITE)
    wheels(m, 0.83, 1.38, -1.32, r)
    arches(m, 0.89, (1.38, -1.32), r, DARK)
    if kind == "police":
        lightbar(m, 1.45, zc-0.05, 1.15)
        m.text(0, 0.89, 1.55, 1.1, 0.34, "पुलिस 112", face="+y", fg=WHITE, bg=BLUE)
    if kind == "trauma":
        for side in (-1, 1):
            m.box(side*0.34, 0.868, 1.45, 0.22, 0.016, 1.2, YELLOW)
            m.box(side*0.34, 1.43, zc-0.08, 0.22, 0.012, 1.45, YELLOW)
            m.box(side*0.92, 0.48, 0, 0.1, 0.1, 2.0, YELLOW)
            m.box(side*0.68, 1.18, -1.9, 0.09, 0.45, 0.12, DARK)
            m.cyl(side*0.98, 0.60, -1.95, 0.13, 0.45, RIM, axis="z")
            m.cyl(side*0.98, 0.60, -2.42, 0.0, 0.5, "#4fd8ff", axis="z", r2=0.11, glow=True)
            for z in (1.0, 1.25):
                m.box(side*0.34, 0.885, z, 0.28, 0.02, 0.07, DARK)
        m.box(0, 1.43, -1.85, 1.9, 0.07, 0.42, DARK)
        m.box(0, 1.475, -2.04, 1.92, 0.04, 0.07, YELLOW)
        lightbar(m, 1.45, zc+0.2, 1.1, BLUE, BLUE)
    m.normalize(length=length)
    return m

def auto(name, lower, roof, police_name=None):
    m = Model(name)
    m.round_min = 0.09
    r = 0.23
    m.box(0, 0.55, -0.35, 1.30, 0.55, 1.55, lower, b=0.1)
    m.box(0, 0.33, 0.25, 1.1, 0.1, 1.9, DARK)
    m.box(0, 0.66, 0.92, 0.82, 0.7, 0.34, lower, b=0.12)
    m.box(0, 0.45, 1.06, 0.52, 0.28, 0.24, lower, b=0.09)
    for x in (-0.55, 0.55):
        for z in (-1.06, 0.82):
            m.bar((x*(0.72 if z > 0 else 1), 0.95, z), (x*(0.72 if z > 0 else 1), 1.68, z-0.04), 0.07, DARK)
    m.box(0, 1.74, -0.12, 1.34, 0.12, 2.02, roof, b=0.05)
    m.box(0, 1.84, -0.15, 1.16, 0.09, 1.75, roof, b=0.04)
    for i in range(6):
        m.box(0, 1.895, -0.82+i*0.27, 1.05, 0.02, 0.05, roof)
    m.box(0, 1.32, 0.86, 0.95, 0.56, 0.03, GLASS_HI)
    m.box(0, 1.03, 0.88, 1.0, 0.07, 0.07, DARK)
    m.box(0, 1.62, 0.84, 1.0, 0.07, 0.07, DARK)
    m.bar((-0.1, 1.06, 0.9), (0.28, 1.2, 0.9), 0.02, BLACK)
    m.box(0, 1.22, -1.10, 1.24, 0.85, 0.07, lower)
    m.box(0, 1.36, -1.145, 0.7, 0.28, 0.015, GLASS)
    m.box(0, 0.82, -0.72, 1.1, 0.14, 0.45, DARK)
    m.box(0, 1.10, -0.97, 1.1, 0.5, 0.14, DARK)
    m.box(0, 0.80, 0.24, 0.42, 0.11, 0.38, DARK)
    m.box(0, 0.58, 0.24, 0.12, 0.34, 0.12, DARK)
    m.bar((-0.3, 1.05, 0.60), (0.3, 1.05, 0.60), 0.04, DARK)
    m.bar((0, 0.9, 0.75), (0, 1.05, 0.60), 0.05, DARK)
    m.cyl(0, 0.72, 1.13, 0.095, 0.06, DARK, axis="z")
    m.cyl(0, 0.72, 1.17, 0.07, 0.025, HEAD, axis="z", glow=True)
    for side in (-1, 1):
        face = "+x" if side > 0 else "-x"
        m.box(side*0.34, 0.86, 1.09, 0.09, 0.07, 0.03, AMBER, glow=True)
        m.box(side*0.5, 0.62, -1.14, 0.14, 0.2, 0.04, RED, glow=True)
        m.box(side*0.58, 1.22, 0.93, 0.07, 0.17, 0.05, DARK)
        m.box(side*0.657, 0.86, -0.35, 0.014, 0.06, 1.5, roof)
        m.box(side*0.62, 0.93, 0.0, 0.035, 0.035, 0.9, RIM)
        m.text(side*0.662, 0.62, -0.62, 0.62, 0.22, "UP 32", face=face, fg=BLACK, bg=roof)
    m.text(0, 0.82, 1.096, 0.5, 0.15, "लखनऊ", face="+z", fg=BLACK, bg=roof)
    plate(m, -1.16, 0.45, "-z", "UP 32 AT 3210")
    wheel(m, "F", 0.001, 1.04, r, w=0.13)
    wheel(m, "RL", 0.60, -0.62, r, w=0.15)
    wheel(m, "RR", -0.60, -0.62, r, w=0.15, seg=24)
    arches(m, 0.64, (-0.62,), r, DARK)
    m.normalize(length=2.65)
    return m

def erickshaw():
    m = Model("VEH_ERickshaw_01")
    m.round_min = 0.08
    r = 0.25
    G, B = "#2e8b57", "#1f5fb0"
    m.box(0, 0.38, -0.35, 1.05, 0.14, 1.75, DARK)
    m.box(0, 0.62, -0.62, 1.12, 0.42, 1.05, B)
    m.box(0, 0.68, 0.86, 0.62, 0.62, 0.3, G, b=0.1)
    for x in (-0.54, 0.54):
        for z in (-1.14, -0.12, 0.62):
            m.cyl(x, 1.28, z, 0.022, 1.08, RIM, seg=8)
        m.cyl(x, 1.0, -0.62, 0.018, 1.0, RIM, axis="z", seg=8)
    m.box(0, 1.85, -0.22, 1.22, 0.07, 2.0, B)
    m.box(0, 1.91, -0.22, 1.02, 0.06, 1.75, B)
    m.box(0, 1.33, 0.72, 0.9, 0.62, 0.025, "#a9d3ea")
    for y in (1.02, 1.64):
        m.cyl(0, y, 0.72, 0.022, 1.1, DARK, axis="x", seg=8)
    for z in (-1.0, -0.2):
        m.box(0, 0.90, z, 0.98, 0.12, 0.34, "#8c4a2f")
    m.box(0, 1.18, -1.12, 0.98, 0.42, 0.09, "#8c4a2f")
    m.box(0, 0.85, 0.28, 0.34, 0.1, 0.34, DARK)
    m.box(0, 0.62, 0.28, 0.1, 0.4, 0.1, DARK)
    m.bar((-0.3, 1.10, 0.62), (0.3, 1.10, 0.62), 0.04, DARK)
    m.bar((0, 0.9, 0.82), (0, 1.1, 0.62), 0.05, DARK)
    m.cyl(0, 0.82, 1.03, 0.09, 0.05, RIM, axis="z")
    m.cyl(0, 0.82, 1.06, 0.065, 0.025, HEAD, axis="z", glow=True)
    for side in (-1, 1):
        m.box(side*0.24, 0.66, 1.02, 0.08, 0.06, 0.03, AMBER, glow=True)
        m.box(side*0.48, 0.66, -1.16, 0.1, 0.14, 0.03, RED, glow=True)
        m.text(side*0.566, 0.62, -0.62, 0.9, 0.22, "ई-रिक्शा", face="+x" if side > 0 else "-x", bg=G)
    plate(m, -1.16, 0.48, "-z", "UP 32 ER 4521")
    wheel(m, "F", 0.001, 1.04, r, w=0.11)
    wheel(m, "RL", 0.58, -0.75, r, w=0.12)
    wheel(m, "RR", -0.58, -0.75, r, w=0.12, seg=24)
    m.normalize(length=2.75)
    return m

def spoke_wheel(m, tag, x, z, r):
    m.part(f"Wheel_{tag}", (x, r, z))
    m.torus(x, r, z, r-0.03, 0.03, TYRE, axis="x", seg=28, side=6)
    m.torus(x, r, z, r-0.075, 0.012, RIM, axis="x", seg=28, side=4)
    for i in range(8):
        a = i*math.pi/8
        m.box(x, r, z, 0.012, (r-0.07)*2+i*0.0005, 0.012, RIM, r=(math.degrees(a), 0, 0), b=0)
    m.cyl(x, r, z, 0.05, 0.1, DARK, axis="x", seg=10)
    m.part("Body")

def cycle_rickshaw():
    m = Model("VEH_CycleRickshaw_01")
    m.round_min = 0.08
    R, B = "#b8322a", "#2860b8"
    r = 0.38
    spoke_wheel(m, "F", 0.001, 0.95, r)
    spoke_wheel(m, "RL", 0.56, -0.62, r)
    spoke_wheel(m, "RR", -0.56, -0.62, r)
    m.cyl(0, r, -0.62, 0.025, 1.12, DARK, axis="x", seg=8)
    for a, b in (((0, r, 0.95), (0, 1.05, 0.72)), ((0, 0.92, 0.75), (0, 0.45, 0.22)), ((0, 0.45, 0.22), (0, r, -0.62)),
                 ((0, 0.45, 0.22), (0, 0.98, 0.14)), ((0, 0.90, 0.16), (0, 0.92, 0.75))):
        m.bar(a, b, 0.045, R)
    m.bar((-0.28, 1.08, 0.70), (0.28, 1.08, 0.70), 0.035, DARK)
    m.box(0, 1.02, 0.14, 0.18, 0.08, 0.3, DARK)
    m.torus(0, 0.45, 0.22, 0.11, 0.018, DARK, axis="x", seg=16, side=4)
    m.box(0.1, 0.34, 0.22, 0.14, 0.03, 0.09, DARK)
    m.box(-0.1, 0.56, 0.22, 0.14, 0.03, 0.09, DARK)
    m.box(0, 0.62, -0.62, 0.92, 0.1, 0.72, R)
    m.box(0, 0.75, -0.66, 0.84, 0.14, 0.5, "#8c4a2f")
    m.box(0, 1.08, -0.94, 0.88, 0.56, 0.09, R)
    for side in (-1, 1):
        m.box(side*0.46, 0.90, -0.66, 0.06, 0.28, 0.58, R)
        m.bar((side*0.45, 1.3, -0.94), (side*0.45, 1.82, -0.98), 0.03, RIM)
        m.bar((side*0.45, 0.95, -0.45), (side*0.45, 1.82, -0.42), 0.03, RIM)
        m.box(side*0.47, 0.90, -0.66, 0.015, 0.09, 0.4, YELLOW)
    for i, (z, y) in enumerate(((-1.06, 1.66), (-0.96, 1.83), (-0.74, 1.90), (-0.50, 1.90), (-0.30, 1.84))):
        m.box(0, y, z, 0.98, 0.06, 0.25, B if i != 2 else "#3f7ad1", r=((i-2)*-14, 0, 0))
    m.normalize(length=2.3)
    return m

def two_wheeler(name, color, kind="scooter"):
    m = Model(name)
    m.round_min = 0.08
    r = 0.25 if kind == "scooter" else 0.31
    zf, zr = (0.64, -0.60) if kind == "scooter" else (0.72, -0.68)
    wheel(m, "F", 0.001, zf, r, w=0.11)
    wheel(m, "R", 0.0, zr, r, w=0.14)
    for side in (-1, 1):
        m.bar((side*0.09, r, zf), (side*0.09, 0.92, zf-0.18), 0.04, RIM)
    if kind == "scooter":
        m.box(0, 0.34, 0.02, 0.38, 0.09, 0.72, DARK)
        m.box(0, 0.68, 0.43, 0.46, 0.68, 0.11, color, r=(-12, 0, 0))
        m.box(0, 0.53, -0.48, 0.42, 0.40, 0.66, color, b=0.15)
        for side in (-1, 1):
            m.box(side*0.23, 0.53, -0.52, 0.09, 0.32, 0.48, color, b=0.04)
            for i in range(4):
                m.box(side*0.279, 0.47+i*0.035, -0.6, 0.008, 0.012, 0.18, DARK)
        m.box(0, 0.54, zf, 0.2, 0.09, 0.42, color)
    else:
        m.box(0, 0.48, 0.02, 0.28, 0.30, 0.48, DARK)
        for i in range(6):
            m.box(0, 0.38+i*0.04, 0.12, 0.34, 0.016, 0.24, RIM)
        m.box(0, 0.83, 0.15, 0.34, 0.24, 0.55, color, b=0.09)
        m.box(0, 0.67, -0.42, 0.26, 0.16, 0.62, color)
        m.box(0, 0.68, 0.45, 0.36, 0.34, 0.22, color, r=(-22, 0, 0))
        m.cyl(0.18, 0.38, -0.5, 0.055, 0.66, RIM, axis="z")
        m.bar((0, 0.55, 0.1), (0, r, zr), 0.07, DARK)
    seat_z = -0.33 if kind == "scooter" else -0.28
    m.box(0, 0.79 if kind == "scooter" else 0.93, seat_z, 0.29, 0.11, 0.66, BLACK)
    m.box(0, 1.01, 0.46, 0.3, 0.18, 0.2, color, b=0.06)
    m.cyl(0, 1.02, 0.575, 0.075, 0.05, HEAD, axis="z", glow=True)
    m.bar((-0.37, 1.09, 0.42), (0.37, 1.09, 0.42), 0.035, DARK)
    for side in (-1, 1):
        m.box(side*0.34, 1.09, 0.42, 0.12, 0.055, 0.055, BLACK)
        m.bar((side*0.23, 1.1, 0.43), (side*0.3, 1.28, 0.40), 0.018, RIM)
        m.cyl(side*0.3, 1.29, 0.40, 0.055, 0.025, RIM, axis="z", seg=12)
        m.box(side*0.17, 0.68, -0.86, 0.07, 0.07, 0.04, AMBER, glow=True)
    m.box(0, 0.69, -0.86, 0.17, 0.1, 0.05, RED, glow=True)
    plate_w = 0.28
    m.box(0, 0.53, -0.91, plate_w, 0.12, 0.02, BLACK)
    m.text(0, 0.53, -0.925, plate_w*0.93, 0.1, "UP 32 BK 77", face="-z", fg=BLACK, bg=WHITE)
    if kind == "ambulance":
        m.box(0, 1.02, -0.76, 0.06, 0.55, 0.5, DARK)
        m.box(0, 1.34, -0.80, 0.78, 0.62, 0.68, WHITE)
        for side in (-1, 1):
            face = "+x" if side > 0 else "-x"
            m.text(side*0.396, 1.20, -0.80, 0.60, 0.17, "AMBULANCE", face=face, fg=RED, bg=WHITE)
            star(m, side*0.398, 1.45, -0.80, 0.24, face)
        m.text(0, 1.34, -1.146, 0.6, 0.2, "108", face="-z", fg=RED, bg=WHITE)
        m.cyl(0, 1.69, -0.78, 0.075, 0.09, BLUE, glow=True)
        for x in (-0.3, 0.3):
            m.box(x, 1.67, -0.52, 0.07, 0.05, 0.07, RED, glow=True)
    m.normalize(length=2.0 if kind == "scooter" else 2.2)
    return m

def bus():
    m = Model("VEH_Bus_City_01")
    m.round_min = 0.3
    C = "#1f62b5"
    m.loft([section(z, hw, 0.55, y1, rt, 0.08, 0.02) for z, hw, y1, rt in
            ((-4.6, 1.18, 3.0, .2), (-4.45, 1.25, 3.08, .25), (4.3, 1.25, 3.08, .25), (4.55, 1.2, 2.95, .25), (4.62, 1.12, 2.7, .2))], C)
    for side in (-1, 1):
        face = "+x" if side > 0 else "-x"
        for i in range(8):
            z = -3.6+i*0.95
            m.box(side*1.255, 2.25, z, 0.02, 1.0, 0.88, DARK)
            m.box(side*1.27, 2.25, z, 0.012, 0.9, 0.78, GLASS)
        m.box(side*1.262, 1.55, 0, 0.012, 0.16, 8.9, WHITE, b=0)
        m.text(side*1.27, 1.16, 0.3, 3.2, 0.42, "नगर बस  CITY BUS", face=face, fg=WHITE, bg=C)
        m.box(side*1.38, 2.3, 4.45, 0.12, 0.45, 0.14, DARK)
        m.box(side*0.85, 0.95, 4.62, 0.36, 0.18, 0.04, HEAD, glow=True)
        m.box(side*0.95, 1.1, -4.62, 0.2, 0.34, 0.04, RED, glow=True)
    m.box(0, 2.0, 4.62, 2.1, 1.35, 0.03, GLASS)
    m.text(0, 2.86, 4.64, 1.5, 0.24, "गोमती नगर", fg="#ffd21f", bg=BLACK)
    m.box(0, 0.7, 4.60, 2.4, 0.3, 0.12, DARK)
    plate(m, 4.67, 0.72, "+z", "UP 32 BS 5120")
    plate(m, -4.63, 0.75, "-z", "UP 32 BS 5120")
    wheels(m, 1.12, 2.9, -2.8, 0.52, w=0.32)
    arches(m, 1.21, (2.9, -2.8), 0.52, DARK)
    m.normalize(length=9.5)
    return m

def suv(name, body, police=False):
    m = Model(name)
    m.round_min = 0.13
    lower = [(-2.2, .86, .60, 1.12, .10), (-2.1, .95, .52, 1.20, .12), (0.7, .96, .50, 1.18, .12), (1.7, .94, .52, 1.10, .14), (2.18, .88, .56, 1.0, .12), (2.28, .78, .62, .92, .08)]
    m.loft([section(z, hw, y0, y1, rt, 0.08, 0.02) for z, hw, y0, y1, rt in lower], body)
    m.loft([section(z, hw, 1.12, y1, rt, 0.02, tp) for z, hw, y1, rt, tp in
            ((-2.16, .90, 1.55, .12, .02), (-1.98, .91, 1.90, .16, .08), (0.35, .91, 1.90, .16, .08), (1.05, .90, 1.18, .02, .01))], GLASS)
    m.loft([section(z, 0.76, y-0.04, y+0.04, 0.038, 0.01) for z, y in ((-1.98, 1.89), (-0.8, 1.93), (0.38, 1.89))], body)
    for side in (-1, 1):
        face = "+x" if side > 0 else "-x"
        for z, lean in ((-1.95, 0), (-0.85, 0), (-0.02, 0)):
            m.tube([(side*0.93, 1.16, z), (side*0.84, 1.87, z-lean)], 0.05, body, seg=8)
        for z in (0.55, -0.45, -1.35):
            m.box(side*0.965, 0.86, z, 0.012, 0.55, 0.016, "#777b82", b=0)
        for z in (0.2, -0.7):
            m.box(side*0.975, 1.02, z, 0.025, 0.045, 0.16, DARK)
        m.box(side*1.08, 1.30, 0.95, 0.2, 0.14, 0.14, body)
        m.box(side*0.98, 0.55, -0.1, 0.2, 0.07, 1.9, DARK)
        m.box(side*0.66, 0.96, 2.27, 0.34, 0.14, 0.05, HEAD, glow=True)
        m.box(side*0.80, 1.05, -2.2, 0.18, 0.36, 0.05, RED, glow=True)
        m.cyl(side*0.72, 1.98, -0.8, 0.025, 2.0, RIM, axis="z", seg=8)
        if police:
            m.box(side*0.968, 0.92, 0, 0.012, 0.16, 3.6, BLUE, b=0)
            m.box(side*0.968, 0.80, 0, 0.012, 0.07, 3.6, YELLOW, b=0)
            m.text(side*0.978, 0.92, -0.35, 1.3, 0.2, "पुलिस  POLICE 112", face=face, fg=WHITE, bg=BLUE)
    m.box(0, 0.86, 2.28, 0.8, 0.24, 0.05, DARK)
    for i in range(5):
        m.box(-0.28+i*0.14, 0.86, 2.31, 0.035, 0.2, 0.02, RIM)
    for z, f in ((2.30, "+z"), (-2.24, "-z")):
        m.box(0, 0.60, z*0.985, 1.85, 0.22, 0.14, DARK)
        plate(m, z*1.02, 0.66, f, bg=WHITE)
    wheels(m, 0.90, 1.48, -1.42, 0.43, w=0.28)
    arches(m, 0.95, (1.48, -1.42), 0.43, DARK)
    if police:
        lightbar(m, 1.99, -0.45, 1.3)
    m.normalize(length=4.6)
    return m

def metro():
    m = Model("VEH_Metro_Train_01")
    body, red = "#d9dde2", "#c9302c"
    for c in (0, 1):
        z0 = -c*10.3
        ends = [(z0-5.0, 1.3, .95, 3.55, .5), (z0-4.5, 1.45, .9, 3.75, .55), (z0+4.0, 1.45, .9, 3.75, .55),
                (z0+4.6, 1.38, .9, 3.5, .6), (z0+5.0, 1.15, 1.0, 2.9, .5)]
        m.loft([section(z, hw, y0, y1, rt, 0.12, 0.06) for z, hw, y0, y1, rt in ends], body)
        m.box(0, 0.65, z0, 2.4, 0.5, 8.6, DARK)
        for side in (-1, 1):
            m.box(side*1.455, 1.45, z0-0.3, 0.014, 0.32, 9.0, red, b=0)
            for i in range(6):
                z = z0-3.6+i*1.35
                m.box(side*1.452, 2.4, z, 0.014, 0.95, 0.78, GLASS)
                if i < 5:
                    m.box(side*1.456, 2.05, z+0.67, 0.012, 1.9, 0.42, "#9aa1ab")
            for zz in (-3.2, 3.2):
                for dz in (-0.55, 0.55):
                    m.cyl(side*1.0, 0.45, z0+zz+dz, 0.42, 0.2, "#3a3d44", axis="x", seg=20)
    m.box(0, 2.45, 5.0, 1.8, 1.0, 0.06, GLASS)
    m.text(0, 3.12, 4.99, 1.5, 0.26, "लखनऊ मेट्रो", fg="#ffd21f", bg=BLACK)
    for x in (-0.8, 0.8):
        m.box(x, 1.55, 5.01, 0.34, 0.16, 0.05, HEAD, glow=True)
        m.box(x, 1.3, 5.01, 0.2, 0.1, 0.05, RED, glow=True)
    m.box(0, 1.85, 5.02, 2.0, 0.18, 0.02, red)
    m.normalize(length=20.3)
    return m

def all_vehicles():
    return [
        van("VEH_Ambulance_Core"),
        van("VEH_Ambulance_KGMU", side_text=("AMBULANCE  |  KGMU TRAUMA", "108"), checker=True, kind="game", hindi=True),
        bus(), metro(),
        suv("VEH_Police_SUV_01", WHITE, police=True), suv("VEH_Car_SUV_01", "#eef0ee"),
        offroad("VEH_Ambulance_Rescue", "#e8651a", ("AMBULANCE", "108 MONSOON RESCUE"), rim="#f07c1e"),
        offroad("VEH_Ambulance_Offroad4x4", "#3f6b33", ("AMBULANCE", "OFFROAD 4X4"), rim="#2c2e33"),
        van("VEH_Ambulance_ICU", s1=BLUE, s2=BLUE, side_text=("ICU CRUISER", "108"), kind="icu"),
        van("VEH_Ambulance_City", s1=RED, s2=BLUE, checker=True, kind="game"),
        van("VEH_Ambulance_Electric", s1="#1f8a3b", s2="#38b24a", side_text=("e-AMBULANCE", "ZERO EMISSION"), front="e-AMBULANCE"),
        car("VEH_Ambulance_TraumaRig", "#1a1b20", "trauma", trim=YELLOW, length=4.6),
        two_wheeler("VEH_Ambulance_Bike", "#cf2b26", "ambulance"),
        car("VEH_Police_Car_01", WHITE, "police", trim=BLUE, text="पुलिस POLICE"),
        offroad("VEH_Police_Jeep_01", "#1d2f63", ("पुलिस", "UP 112"), police=True, extra=None),
        auto("VEH_Auto_GreenYellow", "#23844a", YELLOW),
        auto("VEH_Auto_BlackYellow", "#202126", YELLOW),
        erickshaw(),
        cycle_rickshaw(),
        two_wheeler("VEH_Bike_Scooter_01", "#3476b8", "scooter"),
        two_wheeler("VEH_Bike_Motorcycle_01", "#b4262c", "moto"),
        car("VEH_Car_Sedan_01", "#d9dde2"),
        car("VEH_Car_Hatchback_01", "#3f9c9a", "hatch", length=3.9),
    ]
