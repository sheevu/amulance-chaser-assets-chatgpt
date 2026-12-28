"""Environment, props, signs and 3D UI/FX models."""
import math, random
from lib import Model

BLACK, WHITE, DARK, STEEL = "#15161a", "#f4f4f0", "#2b2d33", "#aeb4bd"
ROAD, LINE, YEL, RED, BLUE = "#4a4b50", "#eeeeea", "#f5c518", "#d4252c", "#1558c0"
SAND, SAND_D, SAND_L, TERRA = "#c99560", "#8f6238", "#e3bd8a", "#b0583a"
PINK, PINK_D, WOOD, LEAF, LEAF2 = "#e7b3a8", "#b9776d", "#6e4526", "#3e8e3a", "#5aab3f"
SIGN_G, MARIGOLD, WATER = "#0d6b45", "#ff9f1a", "#3f8fc4"

def arch_y(cx, ow, spring, rise):
    t = max(0.0, 1-abs(cx)/(ow/2))
    return spring+rise*(t**0.55)

def arch_xs(ow, n):
    # denser samples near the springing and the apex
    return [-ow/2*math.cos(math.pi*i/n) for i in range(n+1)]

def arch_fill(m, x, y0, z, ow, spring, rise, top, depth, color, step=None):
    """Wall slab above a pointed arch, as smooth wedge segments."""
    n = max(12, min(36, int(ow*5)+8))
    xs = arch_xs(ow, n)
    for a, b in zip(xs, xs[1:]):
        m.prism([(x+a, y0+arch_y(a, ow, spring, rise)), (x+b, y0+arch_y(b, ow, spring, rise)), (x+b, y0+top), (x+a, y0+top)],
                z, depth, color)

def arch_trim(m, x, y0, z, ow, spring, rise, thick, color, n=22):
    n = max(12, n)
    pts = [(x-ow/2, y0, z)] + [(x+a, y0+arch_y(a, ow, spring, rise), z) for a in arch_xs(ow, n)] + [(x+ow/2, y0, z)]
    m.tube(pts, thick*0.6, color, seg=6)

def dome(m, x, y, z, r, color, finial="#d9a521"):
    for i in range(5):
        a = i/5*math.pi/2
        b = (i+1)/5*math.pi/2
        m.cyl(x, y+r*(math.sin(a)+math.sin(b))/2, z, r*math.cos(a), r*(math.sin(b)-math.sin(a)), color,
              r2=r*math.cos(b) if i < 4 else r*0.08, seg=14)
    m.cyl(x, y+r*1.18, z, r*0.06, r*0.4, finial, seg=6)
    m.ball(x, y+r*1.42, z, r*0.11, r*0.11, r*0.11, finial, sub_=0)

def chhatri(m, x, y, z, r, color):
    m.cyl(x, y+0.06, z, r*1.15, 0.12, color, seg=8)
    for i in range(6):
        a = i*math.pi/3
        m.box(x+math.cos(a)*r*0.85, y+r*0.75, z+math.sin(a)*r*0.85, r*0.16, r*1.3, r*0.16, color)
    m.cyl(x, y+r*1.45, z, r*1.3, r*0.18, color, seg=8)
    dome(m, x, y+r*1.54, z, r*0.95, color)

def model(name, fn, **kw):
    m = Model(name, **kw)
    fn(m)
    m.normalize()
    return m

# ------------------------------------------------ roads
def road(m):
    m.box(0, 0.05, 0, 12, 0.1, 10, ROAD, b=0)
    for x in (-5.7, 5.7):
        m.box(x, 0.105, 0, 0.14, 0.012, 10, LINE, b=0)
    for x in (-3, 0, 3):
        for z in (-3.75, -1.25, 1.25, 3.75):
            m.box(x, 0.106, z, 0.14, 0.012, 1.25, LINE, b=0)
    random.seed(3)
    for _ in range(70):
        m.box(random.uniform(-5.4, 5.4), 0.102, random.uniform(-4.8, 4.8), random.uniform(.06, .2), 0.006, random.uniform(.06, .2),
              random.choice(["#424348", "#55565b"]), b=0)

def crossing(m):
    road(m)
    for i in range(12):
        m.box(-5.2+i*0.95, 0.115, 4.1, 0.5, 0.014, 1.6, LINE, b=0)

def divider(m):
    for i in range(8):
        z = -1.75+i*0.5
        c = YEL if i % 2 == 0 else BLACK
        m.box(0, 0.12, z, 0.62, 0.24, 0.49, c)
        m.box(0, 0.36, z, 0.42, 0.26, 0.49, c)
        m.box(0, 0.53, z, 0.3, 0.1, 0.49, c)

def footpath(m):
    for i in range(6):
        for j in range(8):
            m.box(-1.25+i*0.5, 0.075, -1.75+j*0.5, 0.49, 0.15, 0.49, ["#c8a58a", "#b98f77"][(i+j) % 2])
    for j in range(8):
        m.box(1.62, 0.09, -1.75+j*0.5, 0.22, 0.18, 0.49, [YEL, BLACK][j % 2])

# ------------------------------------------------ buildings & landmarks
def hospital_gate(m):
    for x in (-4.2, 4.2):
        m.box(x, 2.0, 0, 1.0, 4.0, 1.0, "#e9e4d6")
        m.box(x, 0.2, 0, 1.25, 0.4, 1.25, TERRA)
        m.box(x, 4.15, 0, 1.3, 0.3, 1.3, TERRA)
        dome(m, x, 4.3, 0, 0.45, "#e9e4d6")
        m.box(x, 2.6, 0.54, 0.5, 0.5, 0.06, WHITE)
        m.box(x, 2.6, 0.58, 0.12, 0.38, 0.03, BLUE); m.box(x, 2.6, 0.582, 0.38, 0.12, 0.03, BLUE)
    m.box(0, 4.55, 0, 9.4, 1.0, 0.4, BLUE)
    for f, z in (("+z", 0.21), ("-z", -0.21)):
        m.text(0, 4.55, z, 8.6, 0.92, ["ट्रॉमा सेंटर अस्पताल", "TRAUMA CENTRE HOSPITAL"], face=f, bg=BLUE)
    for side in (-1, 1):
        m.part(f"Gate_{'L' if side > 0 else 'R'}", (side*3.6, 0, 0))
        for i in range(12):
            x = side*(3.55-i*0.27)
            m.box(x, 1.3, 0.55, 0.07, 2.4, 0.07, DARK)
            m.cyl(x, 2.6, 0.55, 0.06, 0.2, "#d9a521", r2=0, seg=6)
        for y in (0.35, 1.5, 2.3):
            m.box(side*2.07, y, 0.55, 3.05, 0.09, 0.09, DARK)
    m.part("Body")

def rumi_darwaza(m):
    D = 2.4
    # central mass with the great arch
    for x in (-4.6, 4.6):
        m.box(x, 6.5, 0, 2.6, 13, D, SAND)
    arch_fill(m, 0, 0, 0, 6.6, 6.0, 4.6, 13.0, D, SAND)
    for k, (ow, sp, rise) in enumerate(((6.6, 6.0, 4.6), (7.1, 6.15, 4.95), (7.6, 6.3, 5.3), (8.1, 6.45, 5.65))):
        for z in (D/2+0.10-k*0.015, -D/2-0.10+k*0.015):
            arch_trim(m, 0, 0, z, ow, sp, rise, 0.24, [SAND_L, SAND_D, SAND_L, SAND_D][k], n=30)
    # inner screen: three arched gateways set back inside the great arch
    zi = -0.55
    for x, ow, sp, rise in ((-2.15, 1.5, 2.6, 1.2), (0, 2.0, 3.1, 1.6), (2.15, 1.5, 2.6, 1.2)):
        arch_fill(m, x, 0, zi, ow, sp, rise, 6.4, 0.5, SAND_L)
        arch_trim(m, x, 0, zi+0.3, ow, sp, rise, 0.13, SAND_D, n=16)
    for x in (-3.1, -1.2, 1.2, 3.1):
        m.box(x, 3.2, zi, 0.45, 6.4, 0.55, SAND)
    m.box(0, 6.5, zi+0.2, 6.6, 0.28, 0.6, SAND_D)
    for x in (-1.9, 0, 1.9):
        m.box(x, 7.45, zi-0.1, 1.2, 1.55, 0.2, SAND_D)
        arch_trim(m, x, 6.7, zi+0.05, 1.0, 0.75, 0.6, 0.11, SAND_L, n=12)
    for i in range(15):                                    # half-dome ribs
        a = math.pi*(i+0.5)/15
        m.tube([(math.cos(a)*3.0, 7.6+math.sin(a)*1.6, D/2-0.1), (math.cos(a)*1.4, 7.6+math.sin(a)*1.2, -0.2), (0, 7.9, -0.8)], 0.07, SAND_L, seg=5)
    for i in range(25):                                   # petal crown
        a = math.pi*i/24
        x, y = math.cos(a)*5.4, 8.0+math.sin(a)*5.6
        if y > 9.0:
            m.box(x, y, D/2, 0.18, 0.75, 0.18, SAND_L, r=(0, 0, math.degrees(a)-90))
            m.ball(math.cos(a)*5.85, 8.0+math.sin(a)*6.05, D/2, 0.13, 0.13, 0.13, SAND_L, sub_=0)
    m.box(0, 13.15, 0, 12.2, 0.3, D+0.3, SAND_D)
    for i in range(19):
        m.box(-5.4+i*0.6, 13.6, 0.95, 0.16, 0.6, 0.16, SAND_L)
        dome(m, -5.4+i*0.6, 13.9, 0.95, 0.19, SAND)
    chhatri(m, 0, 13.3, 0, 1.0, SAND)
    for side in (-1, 1):
        x = side*6.2
        m.cyl(x, 7.6, 1.1, 0.42, 15.2, SAND, seg=10)
        for y in (4, 8, 12, 15.2):
            m.cyl(x, y, 1.1, 0.55, 0.22, SAND_D, seg=10)
        chhatri(m, x, 15.3, 1.1, 0.48, SAND_L)
        # wings: two storeys of arches
        for i in range(4):
            cx = side*(6.9+i*1.9+0.95)
            for y0 in (0, 4.0):
                for px in (-0.78, 0.78):
                    m.box(cx+px, y0+2.0, 0, 0.36, 4.0, D*0.8, SAND)
                m.box(cx, y0+2.0, -0.55, 1.25, 3.9, 0.3, SAND_D, b=0)
                arch_fill(m, cx, y0, 0.45, 1.2, 2.1, 1.0, 3.8, 0.9, SAND, step=0.12)
                arch_trim(m, cx, y0, 0.98, 1.2, 2.1, 1.0, 0.09, SAND_L, n=12)
            m.box(cx, 8.15, 0, 1.92, 0.35, D*0.95, SAND_D)
            for j in range(3):
                dome(m, cx-0.62+j*0.62, 8.35, 0.8, 0.2, SAND_L)
        tx = side*15.1
        m.cyl(tx, 4.6, 0, 1.1, 9.2, SAND, seg=8)
        for y in (0.3, 4.1, 8.2, 9.3):
            m.cyl(tx, y, 0, 1.3, 0.3, SAND_D, seg=8)
        chhatri(m, tx, 9.4, 0, 0.95, SAND_L)

def clock_tower(m):
    B = "#a8432f"
    for y, s, h in ((0.5, 5.0, 1.0), (5.0, 3.6, 8.0), (11.0, 3.0, 4.0), (15.0, 2.7, 4.0), (19.0, 3.2, 4.0)):
        m.box(0, y, 0, s, h, s, B)
        m.box(0, y+h/2+0.1, 0, s+0.45, 0.25, s+0.45, SAND_L)
    for y in (5.0, 11.0, 15.0):
        for f, (dx, dz) in {"+z": (0, 1), "-z": (0, -1), "+x": (1, 0), "-x": (-1, 0)}.items():
            off = {5.0: 1.82, 11.0: 1.52, 15.0: 1.37}[y]
            for k in (-0.6, 0.6):
                m.box(dx*off+k*abs(dz), y, dz*off+k*abs(dx), 0.5 if dz else 0.08, 1.7, 0.08 if dz else 0.5, BLACK)
                m.box(dx*off+k*abs(dz), y+1.0, dz*off+k*abs(dx), 0.7 if dz else 0.1, 0.22, 0.1 if dz else 0.7, SAND_L)
    for dx, dz, ax in ((0, 1, "z"), (0, -1, "z"), (1, 0, "x"), (-1, 0, "x")):
        m.cyl(dx*1.62, 19, dz*1.62, 1.1, 0.12, SAND_L, axis=ax, seg=24)
        m.cyl(dx*1.69, 19, dz*1.69, 0.92, 0.05, WHITE, axis=ax, seg=24)
        for i in range(12):
            a = i*math.pi/6
            u, v = math.sin(a)*0.75, math.cos(a)*0.75
            m.box(dx*1.73+(u if dz else 0), 19+v, dz*1.73+(u if dx else 0), 0.07, 0.14, 0.07, BLACK)
        m.bar((dx*1.75, 19, dz*1.75), (dx*1.75, 19.6, dz*1.75), 0.09, BLACK)
        m.bar((dx*1.76, 19, dz*1.76), (dx*1.76+(0.42 if dz else 0), 19.2, dz*1.76+(0.42 if dx else 0)), 0.09, BLACK)
    chhatri(m, 0, 21.2, 0, 1.35, SAND_L)
    for x in (-1.45, 1.45):
        for z in (-1.45, 1.45):
            chhatri(m, x, 21.1, z, 0.3, SAND_L)

def arcade(m):
    """Hazratganj-style pink heritage shopfront."""
    m.box(0, 3.5, -1.2, 14, 7, 1.6, PINK)
    names = ["किताब घर", "चिकनकारी", "मेडिकल स्टोर", "चाय नाश्ता"]
    colors = ["#e2661f", "#8c2f5e", "#1558c0", "#0d6b45"]
    for i in range(4):
        cx = -5.25+i*3.5
        m.box(cx, 1.3, -0.37, 2.4, 2.6, 0.1, "#5d3b30", b=0)
        for j in range(9):
            m.box(cx, 0.25+j*0.24, -0.29, 2.3, 0.05, 0.05, "#7b5446")
        for px in (-1.55, 1.55):
            m.box(cx+px, 1.7, 0.2, 0.38, 3.4, 0.7, PINK)
            m.box(cx+px, 0.15, 0.2, 0.55, 0.3, 0.85, PINK_D)
        arch_fill(m, cx, 0, 0.2, 2.75, 2.2, 0.9, 3.5, 0.5, PINK, step=0.2)
        arch_trim(m, cx, 0, 0.5, 2.75, 2.2, 0.9, 0.11, WHITE, n=16)
        m.text(cx, 3.75, 0.62, 2.6, 0.5, names[i], bg=colors[i])
        for wx in (-0.75, 0.75):
            m.box(cx+wx, 5.4, -0.36, 0.85, 1.5, 0.1, "#2c6e73")
            arch_trim(m, cx+wx, 4.65, -0.3, 0.95, 1.2, 0.55, 0.1, WHITE, n=10)
    for y in (4.15, 7.0):
        m.box(0, y, 0.15, 14.2, 0.22, 1.0, WHITE)
    for i in range(70):
        x = -6.9+i*0.2
        m.box(x, 4.55, 0.55, 0.08, 0.6, 0.08, WHITE)
        m.box(x, 7.45, -0.5, 0.08, 0.5, 0.08, WHITE)
    for y, z in ((4.9, 0.55), (7.75, -0.5)):
        m.box(0, y, z, 14.1, 0.14, 0.18, WHITE)

def old_building(m, base=TERRA, shop="शर्मा जनरल स्टोर"):
    m.box(0, 4.2, -0.5, 6, 8.4, 4, base)
    for y in (3.0, 5.7, 8.45):
        m.box(0, y, 0.0, 6.3, 0.22, 5.3 if y < 8 else 4.4, SAND_L)
    for x in (-1.5, 1.5):
        m.box(x, 1.2, 1.52, 2.4, 2.4, 0.1, "#46657a", b=0)
        for j in range(10):
            m.box(x, 0.12+j*0.235, 1.6, 2.4, 0.07, 0.04, "#5b7f97")
    for i in range(12):
        m.box(-2.75+i*0.5, 2.68, 2.0, 0.5, 0.07, 1.05, [RED, WHITE][i % 2], r=(20, 0, 0))
    m.text(0, 3.32, 2.67, 4.6, 0.5, shop, bg="#1d4788")
    for y in (4.4, 7.1):
        for x in (-2.0, 0, 2.0):
            m.box(x, y, 1.52, 1.1, 1.6, 0.1, SAND_L)
            m.box(x, y, 1.59, 0.85, 1.35, 0.06, "#2f4a3a")
            m.box(x, y, 1.64, 0.06, 1.35, 0.04, SAND_L)
            arch_trim(m, x, y-0.2, 1.66, 0.95, 0.85, 0.55, 0.1, SAND_L, n=8)
    for i in range(31):
        m.box(-3.0+i*0.2, 6.15, 2.0, 0.06, 0.65, 0.06, "#2f5d50")
    m.box(0, 6.5, 2.0, 6.15, 0.09, 0.1, "#2f5d50")
    for i in range(13):
        m.box(-2.9+i*0.48, 8.85, 1.4, 0.3, 0.55, 0.22, base)
    m.cyl(-1.8, 9.0, -1.2, 0.7, 1.0, "#2b2d33")

def domed_palace(m):
    C = "#efe0c8"
    m.box(0, 0.6, 0, 14, 1.2, 6, SAND_L)
    m.box(0, 3.4, 0, 12, 4.4, 4.5, C)
    for i in range(9):
        x = -5.0+i*1.25
        m.box(x, 2.8, 2.27, 0.7, 2.2, 0.08, SAND_D)
        arch_trim(m, x, 1.3, 2.34, 0.8, 1.9, 0.8, 0.11, WHITE, n=10)
    m.box(0, 5.75, 0, 12.6, 0.3, 5.1, SAND_L)
    for i in range(24):
        m.box(-5.9+i*0.513, 6.15, 2.35, 0.2, 0.5, 0.2, C)
    m.cyl(0, 6.6, 0, 2.0, 1.4, C, seg=12)
    dome(m, 0, 7.3, 0, 2.1, C)
    for x in (-4.2, 4.2):
        m.cyl(x, 6.3, 0, 1.0, 0.8, C, seg=10)
        dome(m, x, 6.7, 0, 1.1, C)
    for x in (-6.0, 6.0):
        for z in (-2.2, 2.2):
            m.cyl(x, 4.2, z, 0.3, 6.0, C, seg=8)
            chhatri(m, x, 7.2, z, 0.35, C)

def courtyard_arch(m):
    for x in (-2.1, 2.1):
        m.box(x, 0.2, 0, 1.0, 0.4, 1.0, SAND_D)
        m.cyl(x, 1.9, 0, 0.33, 3.0, SAND, seg=10)
        m.cyl(x, 3.45, 0, 0.45, 0.2, SAND_L, seg=10)
        m.box(x, 4.4, 0, 0.8, 1.8, 0.8, SAND)
    arch_fill(m, 0, 0, 0, 3.4, 3.2, 1.4, 5.3, 0.6, SAND, step=0.15)
    arch_trim(m, 0, 0, 0.34, 3.4, 3.2, 1.4, 0.13, SAND_L, n=22)
    m.box(0, 5.42, 0, 5.4, 0.25, 1.1, SAND_D)
    for i in range(10):
        dome(m, -2.3+i*0.51, 5.55, 0, 0.17, SAND_L)
    m.bar((0, 4.55, 0.42), (0, 3.95, 0.42), 0.02, BLACK)
    m.box(0, 3.75, 0.42, 0.26, 0.36, 0.26, "#ffc04d", glow=True)
    m.box(0, 3.98, 0.42, 0.34, 0.1, 0.34, BLACK); m.box(0, 3.54, 0.42, 0.3, 0.08, 0.3, BLACK)

# ------------------------------------------------ nature
def leaf(m, p, size, color):
    a, b = random.uniform(0, 6.28), random.uniform(-0.8, 0.8)
    u = (math.cos(a)*size, math.sin(b)*size*0.5, math.sin(a)*size)
    v = (-math.sin(a)*size*0.55, size*0.18, math.cos(a)*size*0.55)
    m.face([(p[0]-u[0], p[1]-u[1], p[2]-u[2]), (p[0]+v[0], p[1]+v[1], p[2]+v[2]),
            (p[0]+u[0], p[1]+u[1], p[2]+u[2]), (p[0]-v[0], p[1]-v[1], p[2]-v[2])], color)

def clump(m, c, r, colors, n, size, squash=0.72):
    for _ in range(n):
        while True:
            q = [random.uniform(-1, 1) for _ in range(3)]
            d = sum(t*t for t in q)
            if 0.25 < d <= 1:
                break
        leaf(m, (c[0]+q[0]*r, c[1]+q[1]*r*squash, c[2]+q[2]*r), size*random.uniform(.75, 1.3), random.choice(colors))

def foliage(m, centres, colors, r, seed):
    random.seed(seed)
    for c in centres:
        m.ball(c[0], c[1], c[2], r*0.55, r*0.4, r*0.55, colors[-1], sub_=1)
        clump(m, c, r, colors, 190, r*0.17)

def gulmohar(m):
    m.cyl(0, 1.3, 0, 0.3, 2.6, WOOD, r2=0.2, seg=8)
    tops = [(-1.7, 4.0, 0.2), (1.6, 3.8, -0.3), (0, 4.9, 0), (-0.8, 4.4, -1.1), (0.8, 4.3, 1.1), (-2.2, 3.1, 0.6), (2.0, 3.0, 0.5)]
    for t in tops:
        m.bar((0, 2.4, 0), (t[0]*0.85, t[1]-0.3, t[2]*0.85), 0.14, WOOD)
    foliage(m, tops, ["#e8431f", "#ff6a1f", "#d63418"], 0.95, 7)

def green_tree(m):
    m.cyl(0, 1.2, 0, 0.24, 2.4, WOOD, r2=0.17, seg=8)
    foliage(m, [(0, 3.3, 0), (-0.8, 2.8, 0.2), (0.8, 2.9, -0.2), (0, 3.9, 0.2)], [LEAF, LEAF2, "#2f7a35"], 0.9, 11)

def palm(m):
    for i in range(12):
        m.cyl(math.sin(i*0.15)*0.2, 0.22+i*0.42, 0, 0.19-i*0.006, 0.4, "#8a6238" if i % 2 else "#755030", seg=8)
    cx = math.sin(11*0.15)*0.2
    for k in range(8):
        a = k*math.pi/4
        pts = []
        for j in range(7):
            d = j*0.36
            pts.append((cx+math.cos(a)*d, 5.0+0.62*math.sin(j/6*math.pi*0.9)-j*j*0.022, math.sin(a)*d))
        for j in range(6):
            m.bar(pts[j], pts[j+1], 0.055, "#2f7a35")
            mid = [(pts[j][n]+pts[j+1][n])/2 for n in range(3)]
            width = 0.62-abs(j-2)*0.11
            slope = math.degrees(math.atan2(pts[j+1][1]-pts[j][1], 0.36))
            m.box(*mid, width, 0.035, 0.37, [LEAF, LEAF2][j % 2], r=(-slope, 90-math.degrees(a), 0))
    for dx in (-0.18, 0.18):
        m.ball(cx+dx, 4.85, 0.1, 0.14, 0.16, 0.14, "#7a4a1d")

def bush_pot(m):
    m.cyl(0, 0.2, 0, 0.2, 0.4, "#b4552d", r2=0.29, seg=12)
    m.cyl(0, 0.43, 0, 0.31, 0.07, "#9c4524", seg=12)
    random.seed(5)
    for _ in range(26):
        x, y, z = random.uniform(-.24, .24), random.uniform(.46, .82), random.uniform(-.24, .24)
        m.box(x, y, z, 0.15, 0.13, 0.15, random.choice([LEAF, LEAF2, "#2f7a35"]))
    for _ in range(12):
        m.ball(random.uniform(-.24, .24), random.uniform(.72, .9), random.uniform(-.24, .24), 0.06, 0.05, 0.06,
               random.choice([MARIGOLD, "#ffc61a"]), sub_=0)

def cloud(m):
    for x, y, r in ((-2.0, 0, 0.9), (-0.8, 0.45, 1.3), (0.8, 0.3, 1.15), (2.0, 0, 0.8), (0, -0.1, 1.2)):
        m.ball(x, y, 0, r*1.1, r*0.62, r*0.8, "#ffd9c2", sub_=1)

def garland(m):
    for x in (-2.5, 2.5):
        m.cyl(x, 1.4, 0, 0.05, 2.8, WOOD, seg=8)
    for row, sag in ((0, 0.45), (1, 0.9)):
        n = 40
        for i in range(n+1):
            t = i/n
            x = -2.5+5*t
            y = 2.75-row*0.15-sag*4*t*(1-t)
            m.ball(x, y, 0, 0.075, 0.07, 0.07, MARIGOLD if i % 4 else "#ffd21f", sub_=0)
            if i % 5 == 0:
                for j in range(1, 4):
                    m.ball(x, y-j*0.11, 0, 0.05, 0.05, 0.05, ["#ff7a1a", MARIGOLD][j % 2], sub_=0)

# ------------------------------------------------ street furniture
def street_light(m):
    m.cyl(0, 0.2, 0, 0.22, 0.4, DARK, seg=10)
    m.cyl(0, 3.6, 0, 0.11, 6.8, STEEL, r2=0.08, seg=10)
    m.bar((0, 6.95, 0), (1.2, 7.35, 0), 0.09, STEEL)
    m.box(1.45, 7.38, 0, 0.7, 0.14, 0.34, DARK)
    m.box(1.45, 7.29, 0, 0.55, 0.05, 0.24, "#fff3c4", glow=True)

def lamp_post(m):
    for y, r, h in ((0.12, 0.26, 0.24), (0.35, 0.18, 0.22), (2.0, 0.07, 3.1), (3.6, 0.12, 0.14)):
        m.cyl(0, y, 0, r, h, "#1f2a26", seg=10)
    m.box(0, 3.98, 0, 0.36, 0.52, 0.36, "#ffcf66", glow=True)
    for x in (-0.19, 0.19):
        for z in (-0.19, 0.19):
            m.box(x, 3.98, z, 0.045, 0.6, 0.045, "#1f2a26")
    m.cyl(0, 4.38, 0, 0.36, 0.24, "#1f2a26", r2=0.08, seg=8)
    m.ball(0, 4.58, 0, 0.08, 0.1, 0.08, "#d9a521", sub_=0)
    m.box(0, 3.68, 0, 0.42, 0.07, 0.42, "#1f2a26")

def electric_pole(m):
    m.cyl(0, 4.0, 0, 0.17, 8.0, "#8d8579", r2=0.12, seg=8)
    for y, w in ((7.6, 2.0), (6.9, 1.5)):
        m.box(0, y, 0, w, 0.12, 0.12, WOOD)
        for x in (-w/2+0.1, -w/4, w/4, w/2-0.1):
            m.cyl(x, y+0.13, 0, 0.05, 0.14, "#2f6f6a", seg=8)
            m.bar((x, y+0.18, -1.5), (x, y+0.08, 0), 0.015, BLACK)
            m.bar((x, y+0.08, 0), (x, y+0.18, 1.5), 0.015, BLACK)
    m.box(0, 5.8, 0.2, 0.5, 0.65, 0.3, "#6e747c")

def traffic_signal(m):
    m.cyl(0, 0.15, 0, 0.25, 0.3, DARK, seg=10)
    for i in range(6):
        m.cyl(0, 0.5+i*0.45, 0, 0.09, 0.45, YEL if i % 2 == 0 else BLACK, seg=10)
    m.cyl(0, 3.4, 0, 0.09, 0.7, STEEL, seg=10)
    m.box(0, 4.25, 0, 0.46, 1.25, 0.36, BLACK)
    for name, y, c in (("Lamp_Red", 4.62, "#ff2b2b"), ("Lamp_Amber", 4.25, "#ffb21a"), ("Lamp_Green", 3.88, "#25d366")):
        m.part(name, (0, y, 0.2))
        m.cyl(0, y, 0.2, 0.13, 0.05, c, axis="z", glow=True)
        m.part("Body")
        m.box(0, y+0.15, 0.27, 0.34, 0.05, 0.18, BLACK)

def gantry(m, boards):
    for x in (-4.6, 4.6):
        m.cyl(x, 2.8, 0, 0.14, 5.6, STEEL, seg=10)
        m.box(x, 0.12, 0, 0.55, 0.24, 0.55, DARK)
    for y in (5.0, 5.6):
        m.box(0, y, 0, 9.4, 0.1, 0.1, STEEL)
    for i in range(18):
        m.bar((-4.6+i*0.51, 5.0, 0), (-4.09+i*0.51, 5.6, 0), 0.05, STEEL)
    for x, lines in boards:
        m.box(x, 4.95, 0.14, 3.9, 1.5, 0.1, WHITE)
        m.text(x, 4.95, 0.2, 3.75, 1.36, lines, bg=SIGN_G)

def sign_post(lines, w=2.2):
    def fn(m):
        for x in (-w*0.35, w*0.35):
            m.cyl(x, 1.2, -0.11, 0.055, 2.4, STEEL, seg=8)
            m.box(x, 0.06, -0.11, 0.24, 0.12, 0.24, DARK)
        m.box(0, 2.55, 0, w+0.12, 0.92, 0.09, WHITE)
        m.text(0, 2.55, 0.05, w, 0.82, lines, bg=SIGN_G)
        m.text(0, 2.55, -0.052, w, 0.82, lines, face="-z", bg=SIGN_G)
    return fn

def billboard(lines_hi, lines_en, bg, accent):
    def fn(m):
        for x in (-2.0, 2.0):
            m.cyl(x, 1.6, -0.15, 0.13, 3.2, STEEL, seg=10)
            m.box(x, 0.15, -0.15, 0.6, 0.3, 0.6, DARK)
            m.bar((x, 0.4, -0.9), (x, 2.6, -0.2), 0.08, STEEL)
        m.box(0, 4.55, 0, 6.2, 3.1, 0.18, DARK)
        for y, c in ((5.93, "#ff9933"), (3.17, "#138808")):
            m.box(0, y, 0.105, 5.95, 0.17, 0.02, c)
        m.text(0, 5.22, 0.11, 5.9, 1.18, lines_hi, fg="#ffffff", bg=bg)
        m.text(0, 4.20, 0.11, 5.9, 0.80, lines_en, fg=bg, bg="#ffffff")
        m.text(0, 3.53, 0.11, 5.9, 0.46, "जनहित में जारी  |  ISSUED IN PUBLIC INTEREST", fg=BLACK, bg=accent)
        for x in (-2, 0, 2):
            m.bar((x, 6.1, 0), (x, 6.35, 0.45), 0.05, STEEL)
            m.box(x, 6.36, 0.55, 0.36, 0.1, 0.22, DARK)
            m.box(x, 6.3, 0.55, 0.28, 0.03, 0.16, "#fff3c4", glow=True)
    return fn

def elephant(m):
    C = "#d3b08a"
    m.box(0, 0.25, 0, 2.0, 0.5, 2.8, SAND_D); m.box(0, 0.6, 0, 1.7, 0.22, 2.5, SAND_L)
    for x in (-0.48, 0.48):
        for z in (-0.65, 0.6):
            m.cyl(x, 1.25, z, 0.27, 1.1, C, seg=8)
            m.cyl(x, 0.78, z, 0.31, 0.14, C, seg=8)
    m.ball(0, 2.1, -0.1, 0.9, 0.85, 1.2, C)
    m.ball(0, 2.5, 1.0, 0.56, 0.62, 0.52, C)
    for side in (-1, 1):
        m.ball(side*0.68, 2.45, 0.85, 0.12, 0.62, 0.45, "#c49e78")
        m.ball(side*0.3, 2.62, 1.45, 0.06, 0.06, 0.04, BLACK, sub_=0)
        m.bar((side*0.26, 2.15, 1.4), (side*0.34, 1.85, 1.85), 0.09, "#f3ead6")
    for i in range(8):
        m.cyl(0, 2.3-i*0.19, 1.48+math.sin(i*0.45)*0.18, 0.21-i*0.017, 0.22, C, seg=8)
    m.bar((0, 2.3, -1.25), (0, 1.5, -1.42), 0.08, C)

def riverfront(m):
    m.box(0, 0.05, -2.2, 8, 0.1, 4, WATER, b=0)
    random.seed(9)
    for _ in range(40):
        m.box(random.uniform(-3.7, 3.7), 0.11, random.uniform(-3.9, -0.5), random.uniform(.25, .8), 0.02, 0.07, "#8fc7e6", b=0)
    m.box(0, 0.25, 0, 8, 0.5, 0.55, SAND)
    for i in range(27):
        m.cyl(-3.9+i*0.3, 0.82, 0, 0.07, 0.62, SAND_L, seg=8)
    m.box(0, 1.18, 0, 8, 0.14, 0.36, SAND)
    for x in (-4, 0, 4):
        m.box(x, 0.75, 0, 0.36, 1.1, 0.46, SAND)
        m.ball(x, 1.45, 0, 0.17, 0.17, 0.17, SAND_L)

def showroom_platform(m):
    m.cyl(0, 0.08, 0, 1.5, 0.16, "#22252c", seg=40)
    m.cyl(0, 0.2, 0, 1.32, 0.08, "#343843", seg=40)
    m.torus(0, 0.25, 0, 1.2, 0.025, "#ffa62b", axis="y", seg=48, side=6, glow=True)
    m.torus(0, 0.1, 0, 1.5, 0.02, "#4fd8ff", axis="y", seg=48, side=6, glow=True)
    for i in range(24):
        a = i*math.pi/12
        m.box(math.cos(a)*1.02, 0.245, math.sin(a)*1.02, 0.2, 0.012, 0.035, WHITE, r=(0, -math.degrees(a)+90, 0))

def notice_board(m):
    for x in (-0.8, 0.8):
        m.cyl(x, 0.8, 0, 0.05, 1.6, WOOD, seg=8)
    m.box(0, 1.7, 0, 2.0, 1.2, 0.1, WOOD)
    m.text(0, 1.7, 0.056, 1.82, 1.04, ["सूचना पट्ट", "PUBLIC NOTICE", "आपातकाल: 108 / 112"], fg=BLACK, bg="#f3e6c4")

def public_board(m):
    m.box(0, 1.6, 0, 1.7, 2.3, 0.14, WOOD)
    m.text(0, 2.35, 0.076, 1.5, 0.55, "उत्तर प्रदेश", fg=WHITE, bg="#e8761b")
    m.text(0, 1.65, 0.076, 1.5, 0.75, ["जन सेवा", "PUBLIC SERVICE"], fg="#14285c", bg=WHITE)
    m.text(0, 0.9, 0.076, 1.5, 0.55, "सेवा  |  सुरक्षा", fg=WHITE, bg="#138808")
    for x in (-0.6, 0.6):
        m.box(x, 0.25, 0, 0.12, 0.5, 0.12, WOOD)

# ------------------------------------------------ props
def stretcher(m):
    for x in (-0.3, 0.3):
        m.cyl(x, 0.72, 0, 0.022, 1.95, STEEL, axis="z", seg=10)
        m.cyl(x, 0.3, 0, 0.018, 1.45, STEEL, axis="z", seg=10)
        m.bar((x, 0.72, -0.6), (x, 0.18, 0.55), 0.035, STEEL)
        m.bar((x, 0.72, 0.6), (x, 0.18, -0.55), 0.035, STEEL)
        for z in (-0.65, 0.65):
            m.cyl(x, 0.085, z, 0.085, 0.055, BLACK, axis="x", seg=16)
            m.cyl(x, 0.085, z, 0.03, 0.065, STEEL, axis="x", seg=10)
            m.bar((x, 0.085, z), (x, 0.32, z*0.92), 0.025, DARK)
        m.cyl(x*1.14, 0.93, 0.05, 0.016, 1.15, STEEL, axis="z", seg=8)
        for z in (-0.5, 0.05, 0.6):
            m.cyl(x*1.14, 0.83, z, 0.013, 0.2, STEEL, seg=8)
    m.box(0, 0.76, -0.15, 0.62, 0.06, 1.55, DARK)
    m.box(0, 0.85, -0.15, 0.58, 0.12, 1.5, "#2f6fc4")
    m.box(0, 0.93, 0.80, 0.58, 0.12, 0.45, "#2f6fc4", r=(-24, 0, 0))
    m.box(0, 1.06, 0.84, 0.44, 0.1, 0.27, WHITE, r=(-24, 0, 0))
    for z in (-0.55, 0.15):
        m.box(0, 0.92, z, 0.63, 0.025, 0.09, BLACK)
        m.box(0, 0.937, z, 0.08, 0.02, 0.07, RED)

def oxygen(m):
    m.cyl(0, 0.55, 0, 0.16, 0.95, "#1e9a5a", seg=20)
    m.cyl(0, 1.07, 0, 0.16, 0.12, "#e8ece9", seg=20, r2=0.07)
    m.cyl(0, 1.17, 0, 0.045, 0.1, STEEL)
    m.box(0, 1.23, 0, 0.14, 0.07, 0.07, STEEL)
    m.torus(0, 1.31, 0, 0.065, 0.014, BLACK, axis="y", seg=16, side=6)
    m.cyl(0.11, 1.22, 0, 0.055, 0.05, WHITE, axis="x")
    m.bar((-0.07, 1.22, 0), (-0.24, 0.8, 0.05), 0.022, "#4cb6d6")
    m.box(-0.25, 0.74, 0.05, 0.1, 0.12, 0.09, "#cdeefa")
    m.text(0, 0.62, 0.163, 0.22, 0.24, ["ऑक्सीजन", "O2"], fg="#14663c", bg=WHITE)
    for x in (-0.13, 0.13):
        m.cyl(x, 0.07, -0.16, 0.07, 0.05, BLACK, axis="x")
        m.bar((x, 0.08, -0.16), (x, 1.05, -0.18), 0.025, DARK)
    m.cyl(0, 1.05, -0.18, 0.018, 0.3, DARK, axis="x", seg=8)
    m.box(0, 0.05, 0, 0.3, 0.04, 0.36, DARK)

def medkit(m):
    m.box(0, 0.16, 0, 0.46, 0.3, 0.22, "#c8252c", b=0.03)
    m.box(0, 0.16, 0.0, 0.47, 0.018, 0.232, "#8f151b")
    for x in (-0.07, 0.07):
        m.box(x, 0.335, 0, 0.025, 0.06, 0.035, BLACK)
    m.box(0, 0.365, 0, 0.17, 0.03, 0.045, BLACK)
    for x in (-0.13, 0.13):
        m.box(x, 0.19, 0.115, 0.05, 0.07, 0.015, STEEL)
    for x in (-0.22, 0.22):
        for y in (0.03, 0.29):
            m.box(x, y, 0.1, 0.035, 0.05, 0.03, STEEL)
    for z in (0.113, -0.113):
        m.box(0, 0.15, z, 0.055, 0.17, 0.012, WHITE); m.box(0, 0.15, z*1.01, 0.17, 0.055, 0.012, WHITE)
    m.text(0, 0.045, 0.114, 0.26, 0.055, "FIRST AID", bg="#c8252c")

def barricade(m):
    for x in (-0.9, 0.9):
        m.bar((x, 0.04, 0.32), (x, 1.05, 0), 0.07, YEL)
        m.bar((x, 0.04, -0.32), (x, 1.05, 0), 0.07, YEL)
        m.box(x, 0.025, 0.32, 0.14, 0.05, 0.16, BLACK); m.box(x, 0.025, -0.32, 0.14, 0.05, 0.16, BLACK)
        m.cyl(x, 1.14, 0, 0.065, 0.1, "#ff8c1a", glow=True)
    for y in (0.98, 0.42):
        for i in range(12):
            m.box(-0.99+i*0.18, y, 0.045, 0.18, 0.15, 0.06, [RED, WHITE][i % 2])
    m.box(0, 0.70, 0.04, 1.6, 0.34, 0.05, YEL)
    m.text(0, 0.70, 0.07, 1.5, 0.3, ["सावधान", "POLICE BARRICADE"], fg=BLACK, bg=YEL)

def cone(m):
    m.box(0, 0.03, 0, 0.42, 0.06, 0.42, BLACK)
    edges = [0.06, 0.2, 0.31, 0.43, 0.54, 0.72]
    rad = lambda y: 0.17-(y-0.06)*(0.14/0.66)
    for i in range(5):
        a, b = edges[i], edges[i+1]
        m.cyl(0, (a+b)/2, 0, rad(a), b-a, ["#ff6a13", WHITE][i % 2], r2=rad(b), seg=24)
    for x in (-0.17, 0.17):
        for z in (-0.17, 0.17):
            m.cyl(x, 0.07, z, 0.025, 0.02, STEEL, seg=10)
    m.torus(0, 0.075, 0, 0.175, 0.018, "#ff6a13", axis="y", seg=24, side=6)

def ramp(m):
    m.prism([(-1.6, 0), (1.6, 0), (1.6, 1.0)], 0, 2.2, DARK, plane="zy")
    n = 8
    ang = math.degrees(math.atan2(1.0, 3.2))
    for i in range(n):
        for j, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
            z = -1.6+3.2/n*(i+.5) + (0 if j in (1, 2) else -0.16)
            zc = max(-1.45, min(1.45, z))
            y = (zc+1.6)/3.2+0.02
            m.box(x*1.07, y, zc, 0.53, 0.03, 0.34, [YEL, BLACK][(i+(0 if j in (1, 2) else 1)) % 2], r=(-ang, 0, 0))
    for x in (-1.15, 1.15):
        for z in (0.2, 1.5):
            m.box(x, (z+1.6)/3.2/2, z, 0.12, (z+1.6)/3.2, 0.12, "#3b3f47")

def chevron(m):
    m.cyl(0, 0.6, 0, 0.05, 1.2, STEEL, seg=8)
    m.box(0, 0.04, 0, 0.4, 0.08, 0.4, DARK)
    m.box(0, 1.55, 0, 0.6, 1.2, 0.07, BLACK)
    for i in range(3):
        y = 1.18+i*0.34
        for side in (-1, 1):
            m.box(side*0.12, y, 0.045, 0.34, 0.11, 0.025, YEL, r=(0, 0, -side*42))

def fruit_cart(m, canopy=True):
    for x in (-0.66, 0.66):
        spoke_z = -0.35
        m.torus(x, 0.4, spoke_z, 0.36, 0.04, WOOD, axis="x", seg=20, side=6)
        for i in range(6):
            m.box(x, 0.4, spoke_z, 0.035, 0.7, 0.035, WOOD, r=(i*30, 0, 0))
    m.cyl(0, 0.4, -0.35, 0.03, 1.3, DARK, axis="x", seg=8)
    m.box(0, 0.78, 0, 1.2, 0.1, 1.8, WOOD)
    for x in (-0.55, 0.55):
        m.box(x, 0.38, 0.75, 0.08, 0.76, 0.08, WOOD)
        m.box(x, 0.93, 0, 0.07, 0.2, 1.8, "#8a5a32")
    random.seed(2)
    cols = ["#ff8c1a", "#d4252c", "#7cbf2e", "#ffd21f"]
    for i in range(6):
        for j in range(9):
            c = cols[min(3, j*4//9)]
            m.ball(-0.42+i*0.168, 0.91+random.uniform(0, .04), -0.75+j*0.187, 0.085, 0.082, 0.085, c, sub_=0)
    if canopy:
        for x in (-0.58, 0.58):
            for z in (-0.82, 0.82):
                m.box(x, 1.45, z, 0.05, 1.2, 0.05, WOOD)
        for i in range(8):
            m.box(-0.61+i*0.175, 2.09, 0, 0.175, 0.07, 1.95, ["#e3a82b", "#c4822a"][i % 2])
            m.box(-0.61+i*0.175, 1.99, 0.99, 0.15, 0.15, 0.03, ["#e3a82b", "#c4822a"][i % 2])

def bench(m):
    for i in range(4):
        m.box(0, 0.46, -0.18+i*0.12, 1.5, 0.05, 0.105, "#8a5a32")
    for i in range(3):
        m.box(0, 0.62+i*0.12, -0.25-i*0.015, 1.5, 0.095, 0.04, "#8a5a32")
    for x in (-0.65, 0.65):
        m.box(x, 0.23, 0.17, 0.07, 0.46, 0.07, DARK)
        m.box(x, 0.45, -0.25, 0.07, 0.9, 0.07, DARK)
        m.box(x, 0.42, -0.04, 0.07, 0.05, 0.45, DARK)

def stall(m):
    m.box(0, 0.5, 0, 1.9, 1.0, 0.8, "#8a5a32")
    m.box(0, 1.04, 0, 2.05, 0.09, 0.95, WOOD)
    for i in range(9):
        m.box(-0.8+i*0.2, 0.5, 0.41, 0.17, 0.85, 0.03, WOOD)
    for x in (-0.95, 0.95):
        for z in (-0.42, 0.42):
            m.cyl(x, 1.6, z, 0.035, 1.1, WOOD, seg=8)
    for i in range(10):
        m.box(-0.95+i*0.21, 2.2, 0.1, 0.21, 0.06, 1.35, [("#1e7d5a"), WHITE][i % 2], r=(10, 0, 0))
    for i in range(6):
        m.cyl(-0.7+i*0.27, 1.23, 0.1, 0.09, 0.28, ["#c9ccd1", "#b8733a", "#d4252c"][i % 3], seg=12)
    m.text(0, 2.0, 0.78, 1.7, 0.28, "चाय  |  समोसा", fg=BLACK, bg=YEL)

def torch(m):
    m.cyl(0, 0.045, 0, 0.03, 0.2, BLACK, axis="z", seg=20)
    m.cyl(0, 0.045, 0.14, 0.045, 0.08, BLACK, axis="z", seg=20, r2=0.045)
    m.cyl(0, 0.045, 0.185, 0.036, 0.012, "#ffe680", axis="z", seg=20, glow=True)
    for i in range(7):
        m.torus(0, 0.045, -0.07+i*0.02, 0.031, 0.003, DARK, seg=20, side=4)
    m.box(0, 0.08, 0.02, 0.018, 0.012, 0.035, RED)
    m.cyl(0, 0.045, -0.11, 0.034, 0.025, STEEL, axis="z", seg=20)

def baton(m):
    m.cyl(0, 0.33, 0, 0.02, 0.62, "#4a2a14", seg=20)
    m.cyl(0, 0.67, 0, 0.023, 0.07, BLACK, seg=20)
    m.cyl(0, 0.08, 0, 0.026, 0.14, BLACK, seg=20)
    for i in range(8):
        m.torus(0, 0.02+i*0.017, 0, 0.027, 0.004, DARK, axis="y", seg=20, side=6)
    m.torus(0, 0.71, 0, 0.022, 0.006, STEEL, seg=20, side=6)

def radio(m):
    m.box(0, 0.09, 0, 0.065, 0.18, 0.038, BLACK)
    m.cyl(-0.018, 0.235, 0, 0.008, 0.11, BLACK, seg=10)
    m.cyl(0.02, 0.19, 0, 0.011, 0.025, STEEL, seg=12)
    m.box(0, 0.14, 0.022, 0.048, 0.035, 0.005, "#7fe0a0", glow=True)
    for i in range(3):
        for j in range(3):
            m.box(-0.016+i*0.016, 0.035+j*0.018, 0.021, 0.011, 0.012, 0.005, STEEL)
    for i in range(3):
        m.box(0, 0.094+i*0.008, 0.021, 0.042, 0.003, 0.004, DARK, b=0)

def rocket(m):
    m.cyl(0, 0.12, 0, 0.11, 0.5, STEEL, axis="z", seg=20)
    m.cyl(0, 0.12, -0.28, 0.13, 0.08, DARK, axis="z", seg=20)
    m.cyl(0, 0.12, 0.3, 0.11, 0.12, RED, axis="z", seg=20, r2=0.03)
    m.cyl(0, 0.12, -0.55, 0.0, 0.46, "#4fd8ff", axis="z", r2=0.095, seg=16, glow=True)
    m.cyl(0, 0.12, -0.47, 0.0, 0.3, "#ffd21f", axis="z", r2=0.055, seg=12, glow=True)
    for y in (-0.005,):
        m.box(0, y+0.02, 0, 0.05, 0.04, 0.3, DARK)

def lightbar_prop(m):
    m.box(0, 0.03, 0, 1.55, 0.06, 0.28, DARK)
    for i, c in enumerate([RED, RED, WHITE, WHITE, BLUE, BLUE]):
        m.box(-0.625+i*0.25, 0.12, 0, 0.23, 0.12, 0.24, c, glow=c != WHITE)
        m.box(-0.625+i*0.25, 0.19, 0, 0.19, 0.02, 0.2, c)

def coin(m):
    m.cyl(0, 0.4, 0, 0.4, 0.08, "#e7a81b", axis="z", seg=32)
    m.torus(0, 0.4, 0.045, 0.33, 0.035, "#ffd84d", seg=32, side=8)
    m.torus(0, 0.4, -0.045, 0.33, 0.035, "#ffd84d", seg=32, side=8)
    for z in (0.05, -0.05):
        for y, w in ((0.55, 0.26), (0.45, 0.26)):
            m.box(0, y, z, w, 0.04, 0.03, "#fff1a6")
        m.box(-0.08, 0.395, z, 0.04, 0.072, 0.028, "#fff1a6")
        m.bar((-0.08, 0.36, z*1.04), (0.1, 0.19, z*1.04), 0.037, "#fff1a6")

def nitro_ring(m):
    m.torus(0, 1.6, 0, 1.4, 0.12, "#ffb21a", seg=48, side=8, glow=True)
    m.torus(0, 1.6, 0, 1.18, 0.04, "#fff1a6", seg=48, side=6, glow=True)
    for i in range(16):
        a = i*math.pi/8
        m.box(math.cos(a)*1.65, 1.6+math.sin(a)*1.65, 0, 0.09, 0.09, 0.09, "#ffd21f", glow=True, r=(0, 0, math.degrees(a)))

def dust(m):
    random.seed(4)
    for _ in range(14):
        r = random.uniform(.1, .28)
        m.ball(random.uniform(-.5, .5), random.uniform(.15, .6), random.uniform(-.5, .5), r, r*0.85, r,
               random.choice(["#cbb8a4", "#b9a896", "#ded0bf"]), sub_=0)

def star_poly(m, R, r, z, depth, color, n=12, cy=1.0, sx=1.3):
    for i in range(n*2):
        a0, a1 = math.pi*i/n, math.pi*(i+1)/n
        r0, r1 = (R, r) if i % 2 == 0 else (r, R)
        m.prism([(0, cy), (math.cos(a0)*r0*sx, cy+math.sin(a0)*r0), (math.cos(a1)*r1*sx, cy+math.sin(a1)*r1)],
                z, depth+i*0.0001, color)

def impact(m):
    star_poly(m, 1.0, 0.5, 0.0, 0.12, RED, cy=1.0, sx=1.0)
    star_poly(m, 0.75, 0.38, 0.05, 0.12, "#ffab19", cy=1.0, sx=1.0)
    star_poly(m, 0.48, 0.24, 0.10, 0.12, "#fff1a6", cy=1.0, sx=1.0)
    random.seed(8)
    for _ in range(14):
        a = random.uniform(0, 6.28); d = random.uniform(1.05, 1.4)
        m.box(math.cos(a)*d, 1+math.sin(a)*d, 0, 0.2, 0.06, 0.06, "#ffab19", r=(0, 0, math.degrees(a)), glow=True)

def popup(lines, color):
    def fn(m):
        star_poly(m, 1.05, 0.78, -0.02, 0.14, BLACK, n=14)
        star_poly(m, 0.95, 0.72, 0.03, 0.14, color, n=14)
        m.text(0, 1.0, 0.108, 1.75, 0.82, lines, fg="#ffe234", bg=color)
        m.text(0, 1.0, -0.098, 1.75, 0.82, lines, face="-z", fg="#ffe234", bg=color)
    return fn

def hospital_building(m):
    W_, BL, GL = "#e9e8e2", "#2b5aa8", "#4e7fa8"
    m.box(0, 7.0, -2.5, 22, 14, 6, W_)
    m.box(-12.6, 5.5, -1.5, 4, 11, 7, W_)
    for y in (2.6, 5.0, 7.4, 9.8, 12.2):
        m.box(0, y-1.05, 0.62, 22.2, 0.22, 0.35, "#c9cbc6")
        for i in range(14):
            x = -9.9+i*1.52
            m.box(x, y, 0.53, 1.12, 1.45, 0.08, "#5d6670")
            m.box(x, y, 0.59, 1.0, 1.33, 0.05, GL)
            m.box(x, y, 0.63, 0.05, 1.33, 0.03, W_)
        for i in range(3):
            m.box(-13.7+i*1.1, y-0.6, 2.03, 0.8, 1.3, 0.08, GL)
    m.box(0, 14.15, -2.5, 22.4, 0.35, 6.4, "#c9cbc6")
    for x in (-7, -1.5, 5.5):
        m.box(x, 15.0, -3.0, 2.6, 1.4, 2.2, W_)
    m.box(0, 3.35, 2.6, 9.0, 0.45, 4.2, W_)
    for x in (-4.1, -1.5, 1.5, 4.1):
        m.cyl(x, 1.6, 4.3, 0.2, 3.2, "#d6d8d4", seg=14)
    m.box(0, 1.35, 0.68, 4.6, 2.7, 0.12, "#33485c")
    for x in (-2.3, -0.75, 0.75, 2.3):
        m.box(x, 1.35, 0.76, 0.1, 2.7, 0.06, STEEL)
    m.text(0, 3.35, 4.72, 8.2, 0.42, "आपातकालीन प्रवेश   EMERGENCY ENTRANCE", bg="#c4272d")
    m.box(7.4, 11.0, 0.8, 4.4, 4.6, 0.3, W_)
    m.text(7.4, 10.5, 0.96, 4.0, 2.6, ["के.जी.एम.यू.", "KGMU", "TRAUMA CENTRE"], fg=BL, bg="#ffffff")
    m.box(7.4, 12.55, 0.98, 0.3, 0.95, 0.06, BL); m.box(7.4, 12.55, 0.981, 0.95, 0.3, 0.06, BL)
    m.box(0, 0.1, 2.0, 24, 0.2, 6.5, "#a8574a")

def kgmu_gate(m):
    BL, W_ = "#17468c", "#e9e8e2"
    for x in (-5.2, 5.2):
        m.box(x, 2.1, 0, 0.9, 4.2, 0.9, W_); m.box(x, 0.25, 0, 1.15, 0.5, 1.15, "#8d9298")
        m.box(x, 4.3, 0, 1.15, 0.22, 1.15, "#8d9298")
        m.ball(x, 4.62, 0, 0.24, 0.24, 0.24, "#ffd98a", sub_=2, glow=True)
    m.box(0, 5.75, 0, 11.6, 2.3, 0.35, W_)
    for f, z in (("+z", 0.19), ("-z", -0.19)):
        m.text(0, 6.33, z, 9.2, 0.98, "के.जी.एम.यू.  KGMU", face=f, fg=BL, bg="#ffffff")
        m.text(0, 5.3, z, 11.3, 1.05, "TRAUMA CENTRE  LUCKNOW", face=f, bg=BL)
    for x in (-5.2, 5.2):
        m.box(x, 4.55, 0, 0.3, 0.3, 0.3, "#8d9298")
    for side in (-1, 1):
        m.part(f"Gate_{'L' if side > 0 else 'R'}", (side*4.7, 0, 0))
        for i in range(13):
            x = side*(4.62-i*0.24)
            m.cyl(x, 1.25, 0.2, 0.028, 2.3, DARK, seg=8)
            m.cyl(x, 2.52, 0.2, 0.05, 0.22, "#d9a521", r2=0, seg=6)
        for y in (0.3, 1.45, 2.2):
            m.box(side*3.18, y, 0.2, 2.95, 0.07, 0.07, DARK)
    m.part("Body")

def up_board(m):
    for x in (-1.9, 1.9):
        m.cyl(x, 1.75, -0.2, 0.17, 3.5, "#6e747c", seg=14); m.box(x, 0.15, -0.2, 0.7, 0.3, 0.7, DARK)
    m.box(0, 5.0, 0, 6.6, 3.3, 0.22, "#8d9298")
    m.text(0, 5.45, 0.125, 6.3, 1.7, ["UP GOVT", "UTTAR PRADESH"], fg="#14387a", bg="#f7f7f4")
    for i, c in enumerate(("#ff9933", "#ffffff", "#138808")):
        m.box(0, 4.48-i*0.14, 0.12, 6.3, 0.14, 0.02, c, b=0)
    m.text(0, 3.82, 0.125, 6.3, 0.62, "उत्तर प्रदेश  |  सेवा, सुरक्षा, सुशासन", bg="#14387a")
    for x in (-2, 0, 2):
        m.bar((x, 6.65, 0), (x, 6.95, 0.6), 0.05, STEEL)
        m.box(x, 6.95, 0.7, 0.4, 0.11, 0.24, DARK); m.box(x, 6.89, 0.7, 0.3, 0.03, 0.18, "#fff3c4", glow=True)

def green_board(m):
    for x in (-1.3, 1.3):
        m.cyl(x, 1.1, -0.1, 0.09, 2.2, DARK, seg=10)
    m.box(0, 2.9, 0, 3.6, 1.6, 0.16, DARK)
    m.text(0, 3.05, 0.09, 3.3, 1.0, ["GREEN CORRIDOR", "GOMTI RIVERSIDE  |  LUCKNOW"], bg="#1c2126")
    m.box(0, 2.35, 0.09, 3.0, 0.08, 0.02, "#38b24a")

def pier(m, x, z, h, w=1.0):
    m.cyl(x, h/2, z, w/2, h, "#b9bcb8", seg=12)
    m.box(x, h-0.25, z, w*2.4, 0.5, w*1.3, "#b9bcb8")

def viaduct(m):
    for z in (-6, 6):
        pier(m, 0, z, 7, 1.5)
    m.box(0, 7.25, 0, 5.0, 0.55, 20, "#c4c6c2")
    for x in (-2.45, 2.45):
        m.box(x, 7.95, 0, 0.18, 0.85, 20, "#c4c6c2")
    for x in (-1.55, -0.45, 0.45, 1.55):
        m.box(x, 7.62, 0, 0.1, 0.16, 20, "#6e747c")
    for i in range(34):
        m.box(0, 7.56, -9.7+i*0.59, 4.0, 0.06, 0.22, "#5c5f66", b=0)
    for z in (-8, 0, 8):
        for x in (-2.45, 2.45):
            m.cyl(x, 9.6, z, 0.07, 2.5, "#6e747c", seg=8)
        m.box(0, 10.8, z, 5.0, 0.08, 0.08, "#6e747c")
    for x in (-1.0, 1.0):
        m.box(x, 10.3, 0, 0.025, 0.025, 20, DARK, b=0)

def flyover(m, gap=False):
    for z in (-4, 4):
        pier(m, 0, z, 5, 1.6)
    m.box(0, 5.3, 0, 9.0, 0.6, 14, "#b9bcb8")
    m.box(0, 5.63, 0, 8.2, 0.08, 14, ROAD, b=0)
    for x in (-3.9, 3.9):
        m.box(x, 5.68, 0, 0.12, 0.02, 14, LINE, b=0)
    for z in (-5.5, -2, 1.5, 5):
        m.box(0, 5.68, z, 0.14, 0.02, 1.6, LINE, b=0)
    for x in (-4.35, 4.35):
        for i in range(28):
            m.box(x, 5.85, -6.75+i*0.5, 0.35, 0.5, 0.49, [YEL, BLACK][i % 2])
        m.tube([(x, 6.55, -7), (x, 6.55, 7)], 0.07, STEEL, seg=8)
        for i in range(8):
            m.cyl(x, 6.3, -6.8+i*1.94, 0.04, 0.5, STEEL, seg=8)
    if gap:
        for i in range(17):
            x = -4+i*0.5
            m.box(x, 5.3, 7.05+(i % 3)*0.13, 0.42, 0.55, 0.3, "#8d8f8b", r=(0, i*13 % 30, 0))
            m.tube([(x, 5.45, 7.0), (x+0.05, 5.2, 7.65+(i % 4)*0.12)], 0.02, "#7a3b22", seg=5)

def stadium(m):
    n = 40
    for i in range(n):
        a = i*2*math.pi/n
        ry = -math.degrees(a)+90
        for R, y, h, c in ((10.5, 1.5, 3.0, "#d8d5cc"), (9.4, 1.2, 1.8, "#3f7fb8"), (8.4, 0.6, 1.0, "#d4664a")):
            m.box(math.cos(a)*R, y, math.sin(a)*R*0.75, 1.75, h, 0.9, c, r=(0, ry, 0))
        m.box(math.cos(a)*10.4, 3.5, math.sin(a)*10.4*0.75, 1.75, 0.15, 2.2, "#f2f3f0", r=(-10, ry, 0))
        m.cyl(math.cos(a)*11.1, 1.7, math.sin(a)*11.1*0.75, 0.13, 3.4, "#aeb4bd", seg=8)
    m.cyl(0, 0.08, 0, 6.6, 0.16, "#4f9a3a", seg=48)
    m.box(0, 0.19, 0, 0.9, 0.04, 3.0, "#c9a86a")
    for x, z in ((-11, -8), (11, -8), (-11, 8), (11, 8)):
        m.cyl(x, 4.5, z, 0.18, 9, STEEL, seg=10)
        m.box(x, 9.4, z, 2.0, 1.1, 0.25, DARK)
        for i in range(4):
            for j in range(2):
                m.box(x-0.72+i*0.48, 9.15+j*0.5, z-math.copysign(0.15, z), 0.36, 0.34, 0.06, "#fff6cf", glow=True)

def civic_building(m):
    C, D_, R_ = "#d9b183", "#a97c50", "#b5402f"
    m.box(0, 0.3, 0, 18, 0.6, 9, D_)
    m.box(0, 3.0, 0, 16, 4.8, 7, C)
    for y in (2.2, 4.3):
        for i in range(12):
            x = -6.9+i*1.255
            m.box(x, y, 3.52, 0.65, 1.35, 0.08, "#4a3527")
            arch_trim(m, x, y-0.7, 3.58, 0.75, 1.1, 0.45, 0.09, "#efe0c8", n=8)
    m.box(0, 5.55, 0, 16.6, 0.3, 7.6, D_)
    m.box(0, 4.0, 3.8, 4.2, 6.4, 1.2, C)
    arch_fill(m, 0, 0.6, 4.5, 2.6, 2.6, 1.3, 5.2, 0.35, C)
    arch_trim(m, 0, 0.6, 4.72, 2.6, 2.6, 1.3, 0.2, "#efe0c8", n=20)
    for x, z, r in ((-7.6, 3.2, 1.0), (7.6, 3.2, 1.0), (-7.6, -3.2, 1.0), (7.6, -3.2, 1.0), (0, 3.4, 1.3)):
        top = 7.3 if x == 0 else 5.6
        m.cyl(x, top+0.5, z, r*0.95, 1.0, C, seg=10)
        dome(m, x, top+1.0, z, r, R_)

def glass_tower(m, round_=False):
    FR, GL = "#c7cfd8", "#4f8fc4"
    if round_:
        for i in range(18):
            r = 3.0-abs(i-7)*0.07-(0.25 if i > 14 else 0)*(i-14)
            m.cyl(0, 1.0+i*1.3, 0, r, 1.15, GL, seg=28)
            m.cyl(0, 1.64+i*1.3, 0, r+0.07, 0.15, FR, seg=28)
        m.cyl(0, 25.4, 0, 0.08, 2.5, STEEL, seg=6)
    else:
        for y, s_, h in ((8.0, 5.0, 16), (19.0, 4.0, 6)):
            m.box(0, y, 0, s_, h, s_, GL)
            for i in range(int(h/1.2)+1):
                m.box(0, y-h/2+i*1.2, 0, s_+0.12, 0.12, s_+0.12, FR, b=0)
            for k in (-s_/2, -s_/6, s_/6, s_/2):
                for f_ in (-s_/2, s_/2):
                    m.box(k, y, f_, 0.1, h, 0.14, FR, b=0); m.box(f_, y, k, 0.14, h, 0.1, FR, b=0)
        m.box(0, 22.4, 0, 2.0, 0.8, 2.0, FR)

def park_gate(m):
    T, D_ = "#c07a55", "#8f5236"
    for x in (-3.4, 3.4):
        m.box(x, 0.35, 0, 1.6, 0.7, 1.6, D_)
        m.box(x, 3.0, 0, 1.05, 4.7, 1.05, T)
        for y in (1.6, 4.4, 5.4):
            m.box(x, y, 0, 1.3, 0.22, 1.3, D_)
        chhatri(m, x, 5.5, 0, 0.6, T)
    arch_fill(m, 0, 0, 0, 5.8, 3.4, 1.7, 6.0, 0.6, T)
    arch_trim(m, 0, 0, 0.34, 5.8, 3.4, 1.7, 0.2, SAND_L, n=26)
    m.box(0, 6.25, 0, 6.0, 0.5, 0.8, D_)
    m.text(0, 5.62, 0.33, 3.8, 0.46, "जनेश्वर पार्क  JANESHWAR PARK", fg="#ffe9b0", bg="#5a3020")
    dome(m, 0, 6.5, 0, 0.55, T)

def elephant_dome(m):
    C = "#c99a78"
    for r, y in ((6.0, 0.4), (5.2, 1.2), (4.4, 2.0)):
        m.cyl(0, y, 0, r, 0.8, C, seg=24)
    m.cyl(0, 3.6, 0, 3.0, 2.4, C, seg=20)
    for i in range(16):
        a = i*math.pi/8
        m.cyl(math.cos(a)*3.15, 3.6, math.sin(a)*3.15, 0.2, 2.4, SAND_L, seg=8)
    dome(m, 0, 4.8, 0, 3.0, C)
    for x in (-4.6, 0, 4.6):
        z = 3.6 if x else 4.9
        m.ball(x, 3.5, z, 0.95, 0.85, 0.9, "#b9a08a", sub_=2)
        m.ball(x, 3.95, z+0.8, 0.6, 0.62, 0.55, "#b9a08a", sub_=2)
        for side in (-1, 1):
            m.ball(x+side*0.7, 3.95, z+0.65, 0.12, 0.6, 0.45, "#a48a74")
            m.tube([(x+side*0.25, 3.6, z+1.2), (x+side*0.35, 3.35, z+1.65)], [0.09, 0.02], "#f3ead6", seg=6)
            m.cyl(x+side*0.45, 2.7, z+0.3, 0.26, 0.9, "#b9a08a", seg=10)
        m.tube([(x, 3.8, z+1.25), (x, 3.0, z+1.5), (x, 2.55, z+1.4), (x, 2.45, z+1.65)], [.24, .17, .12, .09], "#b9a08a", seg=8)

def fountain(m):
    for r, y in ((2.8, 0.25), (1.2, 1.0)):
        m.torus(0, y+0.18, 0, r, 0.18, SAND, axis="y", seg=40, side=8)
        m.cyl(0, y, 0, r, 0.3, SAND, seg=40)
        m.cyl(0, y+0.17, 0, r*0.92, 0.06, WATER, seg=40)
    m.cyl(0, 0.75, 0, 0.3, 0.8, SAND_L, seg=12)
    m.tube([(0, 1.2, 0), (0, 4.6, 0)], [0.16, 0.05], "#d6f0ff", seg=10)
    for k in range(10):
        a = k*math.pi/5
        pts = [(math.cos(a)*d, 1.3+2.4*d*(1.5-d)*1.4+0.2, math.sin(a)*d) for d in (0.1, 0.45, 0.8, 1.15, 1.5, 1.9)]
        m.tube(pts, [.06, .05, .045, .035, .03, .02], "#d6f0ff", seg=6)

def cable_bridge(m):
    C = "#d5d8d4"
    m.box(0, 3.0, 0, 6.0, 0.5, 30, C); m.box(0, 3.28, 0, 5.2, 0.06, 30, ROAD, b=0)
    for z in (-12, -5, 5, 12):
        m.cyl(0, 1.4, z, 0.55, 2.8, C, seg=12)
    for x in (-3.2, 3.2):
        m.tube([(x, 0, 0), (x*0.35, 16, 0)], [0.55, 0.3], C, seg=10)
        for i in range(1, 8):
            for zz in (-1, 1):
                m.tube([(x*0.45, 15.4-i*0.55, 0), (x*0.92, 3.3, zz*i*1.8)], 0.035, "#f2f3f0", seg=4)
        m.tube([(x, 3.95, -15), (x, 3.95, 15)], 0.07, STEEL, seg=6)
    m.box(0, 12.4, 0, 3.0, 0.45, 0.5, C)

def hedge(m):
    random.seed(21)
    m.box(0, 0.35, 0, 3.0, 0.6, 0.6, "#2f7a35", b=0.15)
    for i in range(7):
        clump(m, (-1.3+i*0.43, 0.5, 0), 0.4, [LEAF, LEAF2, "#2f7a35"], 90, 0.085, 0.8)
    for _ in range(36):
        m.ball(random.uniform(-1.45, 1.45), random.uniform(0.55, 0.85), random.choice([-1, 1])*random.uniform(.2, .36), .05, .045, .05,
               random.choice(["#e2364f", "#ff6a8a", "#d4252c"]), sub_=0)

def topiary(m):
    random.seed(31)
    m.cyl(0, 0.15, 0, 0.45, 0.3, "#b4552d", seg=20)
    m.cyl(0, 0.5, 0, 0.07, 0.6, WOOD, seg=8)
    for y, r in ((0.85, 0.55), (1.35, 0.42), (1.78, 0.29), (2.08, 0.17)):
        m.ball(0, y, 0, r*0.85, r*0.6, r*0.85, "#2f7a35", sub_=2)
        clump(m, (0, y, 0), r, [LEAF, "#2f7a35"], 120, 0.07, 0.65)

def flag_poles(m):
    for i, c in enumerate(("#2b5aa8", "#f2f3f0", "#1f8a5a")):
        x = -1.2+i*1.2
        m.cyl(x, 0.1, 0, 0.18, 0.2, "#8d9298", seg=14)
        m.cyl(x, 3.0, 0, 0.045, 6.0, STEEL, seg=10)
        m.ball(x, 6.05, 0, 0.08, 0.08, 0.08, "#d9a521", sub_=1)
        for k in range(8):
            z = math.sin(k*0.9)*0.07
            m.box(x+0.08+k*0.11, 5.55-k*0.012, z, 0.115, 0.6, 0.03, c, b=0)

def guardrail(m):
    for i in range(7):
        m.box(-3+i, 0.45, -0.08, 0.1, 0.9, 0.1, STEEL)
    for y in (0.5, 0.8):
        m.box(0, y, 0, 6.2, 0.19, 0.06, STEEL, b=0.02)
        m.box(0, y, 0.035, 6.2, 0.04, 0.02, "#8d9298", b=0)
    m.tube([(-3.1, 1.02, -0.08), (3.1, 1.02, -0.08)], 0.045, STEEL, seg=10)

def direction(hi, en, bg=SIGN_G, two=None):
    def fn(m):
        m.cyl(-2.1, 2.9, -0.12, 0.13, 5.8, STEEL, seg=12); m.box(-2.1, 0.15, -0.12, 0.55, 0.3, 0.55, DARK)
        m.box(-0.45, 5.6, -0.12, 3.4, 0.12, 0.12, STEEL)
        boards = [(5.0, hi, en)] + ([(3.9,)+two] if two else [])
        for y, h_, e_ in boards:
            m.box(0.05, y, 0, 3.75, 1.02, 0.09, WHITE)
            m.text(0.05, y, 0.052, 3.62, 0.9, [h_, e_], bg=bg)
    return fn

def all_environment():
    M = model
    out = [
        M("ENV_KGMU_Building_01", hospital_building), M("ENV_KGMU_Gate_01", kgmu_gate),
        M("ENV_Govt_Billboard_04", up_board), M("ENV_Billboard_GreenCorridor", green_board),
        M("ENV_Metro_Viaduct_01", viaduct), M("ENV_Flyover_Segment_01", flyover),
        M("ENV_Flyover_Broken_01", lambda m: flyover(m, True)), M("ENV_Stadium_01", stadium, bevel=False),
        M("ENV_Building_Civic_01", civic_building, bevel=False), M("ENV_Building_GlassTower_01", glass_tower, bevel=False),
        M("ENV_Building_GlassTower_02", lambda m: glass_tower(m, True)), M("ENV_Landmark_JaneshwarGate", park_gate),
        M("ENV_Landmark_ElephantDome", elephant_dome), M("ENV_Fountain_01", fountain),
        M("ENV_Bridge_CableStayed", cable_bridge, bevel=False), M("ENV_Hedge_Flowers_01", hedge),
        M("ENV_Tree_Topiary", topiary), M("ENV_FlagPoles_01", flag_poles), M("ENV_Guardrail_01", guardrail),
        M("ENV_Sign_ShaheedPath", direction("शहीद पथ  >>", "SHAHEED PATH ELEVATED")),
        M("ENV_Sign_KisanPath", direction("किसान पथ", "KISAN PATH  >>", "#1558c0")),
        M("ENV_Sign_ITCity", direction("आई.टी. सिटी", "IT CITY  >>")),
        M("ENV_Sign_Parks", direction("जनेश्वर पार्क", "JANESHWAR PARK  >>", two=("अम्बेडकर पार्क", "AMBEDKAR PARK  >>"))),
        M("ENV_Sign_Metro", direction("लखनऊ मेट्रो", "<<  LUCKNOW METRO")),
        M("ENV_Sign_GomtiRiver", direction("गोमती नदी", "GOMTI RIVER", "#1558c0")),
        M("ENV_Road_Straight_01", road), M("ENV_Road_Crossing_01", crossing), M("ENV_Divider_01", divider),
        M("ENV_Footpath_01", footpath), M("ENV_Hospital_Gate_01", hospital_gate),
        M("ENV_Landmark_RumiDarwaza", rumi_darwaza, bevel=False), M("ENV_Landmark_ClockTower", clock_tower),
        M("ENV_Landmark_DomedPalace", domed_palace), M("ENV_Building_HazratganjArcade", arcade, bevel=False),
        M("ENV_Building_Old_01", old_building),
        M("ENV_Building_Old_02", lambda m: old_building(m, "#d8c39a", "गुप्ता मेडिकल हॉल")),
        M("ENV_Building_CourtyardArch", courtyard_arch),
        M("ENV_Tree_Gulmohar", gulmohar), M("ENV_Tree_Green_01", green_tree), M("ENV_Tree_Palm", palm),
        M("ENV_Plant_Pot_01", bush_pot), M("ENV_Sky_Cloud_01", cloud), M("ENV_Garland_Marigold", garland),
        M("ENV_StreetLight_01", street_light), M("ENV_StreetLight_Heritage", lamp_post),
        M("ENV_Electric_Pole", electric_pole), M("ENV_Traffic_Signal_01", traffic_signal),
        M("ENV_RoadSign_Gantry", lambda m: gantry(m, [(-2.1, ["रूमी दरवाज़ा  >>", "RUMI DARWAZA"]),
                                                      (2.1, ["के.जी.एम.यू. ट्रॉमा सेंटर", "KGMU TRAUMA CENTRE"])])),
        M("ENV_Govt_Billboard_01", billboard(["एम्बुलेंस को रास्ता दें", "आपकी एक जगह, किसी की ज़िंदगी"], ["GIVE WAY TO AMBULANCE"], "#14438c", "#ffd21f")),
        M("ENV_Govt_Billboard_02", billboard(["सड़क सुरक्षा, जीवन रक्षा", "हेलमेट और सीट बेल्ट ज़रूर पहनें"], ["ROAD SAFETY SAVES LIVES"], "#0d6b45", "#ffd21f")),
        M("ENV_Govt_Billboard_03", billboard(["आपातकाल में तुरंत कॉल करें", "एम्बुलेंस 108  |  पुलिस 112"], ["EMERGENCY? DIAL 108 / 112"], "#a81f2b", "#ffffff")),
        M("ENV_Statue_Elephant", elephant), M("ENV_Riverfront_Railing", riverfront),
        M("ENV_Showroom_Platform", showroom_platform), M("ENV_Public_Board_01", public_board),
    ]
    return out

def police_barrier(m):
    Y = "#f2b91d"
    for x in (-0.85, 0.85):
        m.tube([(x, 0.05, 0), (x, 1.05, 0)], 0.035, Y, seg=10)
        m.box(x, 0.03, 0, 0.09, 0.06, 0.55, Y)
    for y in (0.3, 1.05):
        m.tube([(-0.85, y, 0), (0.85, y, 0)], 0.035, Y, seg=10)
    for i in range(11):
        m.cyl(-0.7+i*0.14, 0.675, 0, 0.014, 0.75, Y, seg=8)
    m.box(0, 0.72, 0.03, 0.9, 0.3, 0.03, Y)
    m.text(0, 0.72, 0.048, 0.86, 0.27, ["लखनऊ पुलिस", "STOP - CHECK"], fg=BLACK, bg=Y)

def tri_ramp(m):
    m.prism([(-1.5, 0), (1.5, 0), (0.2, 1.2)], 0, 2.2, DARK, plane="zy")
    ang = math.degrees(math.atan2(1.2, 1.7))
    L = math.hypot(1.7, 1.2)
    for i in range(10):
        x = -0.99+i*0.22
        m.box(x, 0.61, -0.655, 0.2, 0.05, L, [YEL, BLACK][i % 2], r=(-ang, 0, 0), b=0.01)
    for i in range(10):
        x = -0.99+i*0.22
        m.box(x, 0.61, 0.855, 0.2, 0.05, math.hypot(1.3, 1.2), [YEL, BLACK][i % 2], r=(math.degrees(math.atan2(1.2, 1.3)), 0, 0), b=0.01)
    for x in (-1.12, 1.12):
        m.tube([(x, 0.03, -1.5), (x, 1.22, 0.2), (x, 0.03, 1.5)], 0.04, STEEL, seg=8)

def wood_ramp(m):
    for i in range(9):
        z = -1.0+i*0.25
        m.box(0, 0.06+i*0.085, z, 1.6, 0.05, 0.27, ["#b57d45", "#a56f3b"][i % 2], r=(-19, 0, 0))
    for x in (-0.72, 0.72):
        m.tube([(x, 0.03, -1.1), (x, 0.72, 1.0)], 0.04, WOOD, seg=6)
        m.box(x, 0.36, 1.0, 0.09, 0.72, 0.09, WOOD)
        m.box(x, 0.03, 0, 0.09, 0.07, 2.15, WOOD)

def dustbin(m):
    m.cyl(0, 0.55, 0, 0.24, 0.75, "#2f7a35", seg=20, r2=0.3)
    m.torus(0, 0.93, 0, 0.3, 0.025, "#1f5a27", axis="y", seg=24, side=6)
    m.cyl(0, 0.99, 0, 0.31, 0.09, "#1f5a27", seg=20, r2=0.18)
    for x in (-0.18, 0.18):
        m.cyl(x, 0.09, -0.16, 0.09, 0.07, BLACK, axis="x")
    m.box(0, 0.12, 0.1, 0.08, 0.14, 0.08, DARK)
    m.text(0, 0.6, 0.285, 0.34, 0.2, ["स्वच्छ लखनऊ", "USE ME"], fg=WHITE, bg="#2f7a35")

def bollard(m):
    m.cyl(0, 0.04, 0, 0.14, 0.08, DARK, seg=16)
    m.cyl(0, 0.45, 0, 0.075, 0.8, DARK, seg=16, r2=0.065)
    for y in (0.62, 0.74):
        m.cyl(0, y, 0, 0.08, 0.05, "#d9a521", seg=16)
    m.ball(0, 0.9, 0, 0.09, 0.09, 0.09, DARK, sub_=2)

def stool(m):
    m.cyl(0, 0.44, 0, 0.2, 0.05, "#2860b8", seg=24)
    for x in (-0.13, 0.13):
        for z in (-0.13, 0.13):
            m.tube([(x*1.2, 0, z*1.2), (x*0.9, 0.42, z*0.9)], 0.022, "#2860b8", seg=8)
    m.torus(0, 0.18, 0, 0.19, 0.012, "#2860b8", axis="y", seg=24, side=6)

def kettle(m):
    A = "#c9ccd1"
    m.cyl(0, 0.11, 0, 0.13, 0.2, A, seg=24, r2=0.11)
    m.ball(0, 0.21, 0, 0.11, 0.045, 0.11, A, sub_=2)
    m.ball(0, 0.265, 0, 0.02, 0.022, 0.02, BLACK, sub_=1)
    m.tube([(0.11, 0.08, 0), (0.19, 0.15, 0), (0.22, 0.24, 0)], [.028, .019, .013], A, seg=10)
    m.tube([(-0.09, 0.22, 0), (-0.07, 0.33, 0), (0.03, 0.35, 0), (0.08, 0.24, 0)], 0.012, BLACK, seg=8)

def yellow_stretcher(m):
    Y = "#e9b41f"
    for x in (-0.32, 0.32):
        m.tube([(x, 0.78, -0.98), (x, 0.78, 0.98)], 0.028, Y, seg=10)
        m.tube([(x, 0.3, -0.7), (x, 0.3, 0.7)], 0.022, Y, seg=10)
        m.tube([(x, 0.78, -0.65), (x, 0.17, 0.6)], 0.024, Y, seg=8)
        m.tube([(x, 0.78, 0.65), (x, 0.17, -0.6)], 0.024, Y, seg=8)
        for z in (-0.68, 0.68):
            m.tube([(x, 0.31, z), (x, 0.16, z)], 0.025, STEEL, seg=8)
            m.lathe_x(x, 0.09, z, [(-.028, .06), (-.035, .09), (.035, .09), (.028, .06)], BLACK, 18)
            m.cyl(x, 0.09, z, 0.03, 0.085, STEEL, axis="x", seg=10)
    m.box(0, 0.82, 0, 0.62, 0.07, 1.9, DARK)
    m.box(0, 0.91, -0.1, 0.56, 0.12, 1.65, WHITE, b=0.045)
    m.box(0, 1.02, 0.77, 0.4, 0.11, 0.3, WHITE, b=0.045)
    for z in (-0.6, 0.0, 0.45):
        m.box(0, 0.975, z, 0.6, 0.022, 0.07, BLACK)

def confetti(m):
    random.seed(12)
    cols = ["#ff3d6e", "#ffd21f", "#2ecc71", "#3aa0ff", "#b561ff", "#ff8c1a"]
    for _ in range(260):
        leaf(m, (random.uniform(-2.5, 2.5), random.uniform(0.02, 3.6), random.uniform(-2.5, 2.5)), 0.065, random.choice(cols))

def finish_line(m):
    for i in range(20):
        for j in range(4):
            m.box(-4.75+i*0.5, 0.01, -0.75+j*0.5, 0.5, 0.02, 0.5, [WHITE, BLACK][(i+j) % 2], b=0)

def all_props():
    M = model
    return [
        M("PRP_Barrier_Police_Yellow", police_barrier), M("PRP_Ramp_Triangle", tri_ramp), M("PRP_Ramp_Wood", wood_ramp),
        M("PRP_Dustbin_01", dustbin), M("PRP_Bollard_01", bollard), M("PRP_Stool_01", stool), M("PRP_Kettle_Chai", kettle),
        M("PRP_Stretcher_Yellow", yellow_stretcher), M("PRP_FinishLine_Checker", finish_line),
        M("PRP_Stretcher_01", stretcher), M("PRP_Oxygen_Cylinder", oxygen), M("PRP_Medical_Kit", medkit),
        M("PRP_Barricade_01", barricade), M("PRP_Cone_01", cone), M("PRP_Ramp_Jump", ramp),
        M("PRP_Sign_Chevron", chevron),
        M("PRP_Sign_Hazratganj", sign_post(["हज़रतगंज", "HAZRATGANJ"])),
        M("PRP_Sign_RumiDarwaza", sign_post(["रूमी दरवाज़ा", "RUMI DARWAZA"])),
        M("PRP_Sign_KGMU", sign_post(["के.जी.एम.यू.", "KGMU TRAUMA CENTRE"])),
        M("PRP_Sign_Hospital", sign_post(["अस्पताल", "<<  HOSPITAL"])),
        M("PRP_Notice_Board", notice_board), M("PRP_Cart_Fruit", fruit_cart),
        M("PRP_Cart_Fruit_Open", lambda m: fruit_cart(m, False)), M("PRP_Stall_Chai", stall), M("PRP_Bench_01", bench),
        M("PRP_Torch", torch), M("PRP_Baton", baton), M("PRP_Walkie_Talkie", radio),
        M("PRP_Rocket_Booster", rocket), M("PRP_Siren_LightBar", lightbar_prop),
    ]

def all_ui():
    M = model
    return [
        M("UI3D_Popup_Kick_100", popup(["+100", "KICK!"], "#c4272d")),
        M("UI3D_Popup_BhaukaalDrift_200", popup(["+200", "BHAUKAAL DRIFT!"], "#c4272d")),
        M("UI3D_Coin", coin), M("UI3D_Popup_PatientSaved", popup(["PATIENT", "SAVED!"], "#c4272d")),
        M("UI3D_Popup_StuntJump_300", popup(["+300", "STUNT JUMP!"], "#c4272d")),
        M("UI3D_Popup_SirenWave", popup(["SIREN WAVE!", "RASTA CLEAR!"], "#c4272d")),
        M("UI3D_Popup_ShabashNitro", popup(["SHABASH!", "NITRO!!"], "#c4272d")),
        M("UI3D_Popup_MetroRace", popup(["METRO KE SAATH", "RACE!"], "#1558c0")),
        M("UI3D_Popup_Bhaukaal", popup(["भौकाल!", "BHAUKAAL!"], "#c4272d")),
        M("UI3D_Popup_Kick", popup(["KICK!"], "#e8651a")), M("FX_Confetti_01", confetti), M("FX_Impact_Burst", impact), M("FX_Nitro_Ring", nitro_ring), M("FX_Dust_Puff", dust),
    ]
