"""All human characters. Built at ~1.7 m, front = +Z."""
import math
from lib import Model

BLACK, WHITE = "#15161a", "#f4f4f0"
SKIN = {"light": "#d89a6c", "mid": "#bd7c4f", "deep": "#9b603c"}
KHAKI, KHAKI_D = "#b39a5f", "#94804b"
NAVY, BLUE = "#1c2a55", "#1f4fb8"
GOLD = "#e7b32b"

def ring(cx, y, cz, rx, rz, n=18, p=2.0):
    """Superellipse ring in the XZ plane."""
    out = []
    for i in range(n):
        a = 2*math.pi*i/n
        c, sn = math.cos(a), math.sin(a)
        out.append((cx+rx*math.copysign(abs(c)**(2/p), c), y, cz+rz*math.copysign(abs(sn)**(2/p), sn)))
    return out

def body_base(m, s, k, shirt, pants, shoes, belt, female, gear):
    bare = "skirt" in gear or "saree" in gear
    leg = s if bare else pants
    for side, tag in ((-1, "R"), (1, "L")):
        x = side*0.098*k
        m.part(f"Leg_{tag}", (x, 0.90, 0))
        prof = [(0.94, .088), (0.82, .092), (0.68, .074), (0.54, .060), (0.49, .065), (0.43, .058), (0.33, .066),
                (0.22, .055), (0.13, .047 if bare else .058), (0.095, .044 if bare else .060)]
        m.loft([ring(x, y, 0, r*k, r*k*1.05, 14) for y, r in prof], leg)
        sandal = "sandal" in gear
        def shoe(sections, color):
            rings = []
            for z, hw, y0, y1 in sections:
                cy, ry = (y0+y1)/2, (y1-y0)/2
                rings.append([(px, py, z) for px, _, py in
                              [(x+hw*math.copysign(abs(math.cos(a))**0.7, math.cos(a)), 0,
                                cy+ry*math.copysign(abs(math.sin(a))**0.7, math.sin(a)))
                               for a in (2*math.pi*i/14 for i in range(14))]])
            m.loft(rings, color)
        sole = "#5a3418" if sandal else "#26262a" if shoes != WHITE else "#d9d9d4"
        shoe([(-0.085, .045, 0.004, .032), (-0.06, .072, 0, .036), (0.06, .070, 0, .034), (0.13, .083, 0, .034),
              (0.185, .060, 0.004, .032), (0.20, .025, 0.01, .028)], sole)
        if sandal:
            shoe([(-0.07, .038, .03, .085), (-0.02, .058, .03, .095), (0.07, .060, .03, .08), (0.14, .058, .03, .062),
                  (0.175, .03, .03, .05)], s)
            for zz in (0.02, 0.10):
                m.box(x, 0.085 if zz < .05 else 0.068, zz, 0.128, 0.018, 0.034, "#5a3418")
        else:
            shoe([(-0.078, .040, .03, .125), (-0.045, .066, .03, .15), (0.02, .066, .03, .135), (0.085, .066, .03, .095),
                  (0.15, .068, .03, .078), (0.19, .035, .03, .06)], shoes)
            for i in range(4):
                m.box(x, 0.142-i*0.010, 0.040+i*0.022, 0.066, 0.008, 0.009, "#c9c9c4" if shoes == WHITE else "#77777e")
        if not bare:
            m.tube([(x, 0.90, 0.092*k), (x, 0.52, 0.062*k), (x, 0.14, 0.060*k)], 0.004, pants, seg=4)
    m.part("Torso", (0, 0.86, 0))
    low = shirt if "saree" in gear else pants
    w = (lambda y, r: r*0.9 if female and 0.99 < y < 1.2 else r)
    prof = [(0.855, .165, .098, low), (0.90, .198, .116, low), (0.955, .192, .114, low), (1.00, .172, .106, shirt),
            (1.09, .172, .108, shirt), (1.20, .197, .120, shirt), (1.29, .218, .124, shirt), (1.36, .226, .118, shirt),
            (1.415, .212, .100, shirt), (1.448, .140, .080, shirt), (1.462, .062, .060, shirt)]
    if female:
        prof = [(y, rx*(0.90 if y > 1.2 else 1.0), rz, c) for y, rx, rz, c in prof]
    m.loft([ring(0, y, 0, w(y, rx)*k, rz*k, 20, 2.6) for y, rx, rz, _ in prof], [c for *_, c in prof][:-1])
    m.loft([ring(0, y, 0, w(y, .178)*k, .113*k, 20, 2.6) for y in (0.952, 1.0)], belt, cap=False)
    m.box(0, 0.976, 0.117*k, 0.075, 0.046, 0.014, "#c9ccd1")
    m.box(0, 0.976, 0.125*k, 0.045, 0.024, 0.006, "#8d9298")
    for bx in (-0.13, -0.065, 0.065, 0.13):
        m.box(bx*k, 0.976, 0.108*k, 0.018, 0.064, 0.012, belt)

def arm(m, side, tag, sx, aw, k, s, shirt, sleeve):
    m.part(f"Arm_{tag}", (sx, 1.38, 0))
    r = aw/0.11
    pts = [(sx-side*0.028, 1.405, 0), (sx-side*0.004, 1.372, 0), (sx+side*0.008, 1.27, 0), (sx+side*0.014, 1.13, 0.004)]
    m.tube(pts, [.030*r, .053*r, .050*r, .045*r], shirt, seg=14)
    low = shirt if sleeve == "long" else s
    if sleeve == "short":
        m.tube([(sx+side*0.0135, 1.15, 0.003), (sx+side*0.0145, 1.118, 0.004)], .052*r, shirt, seg=14)
    m.tube([(sx+side*0.014, 1.13, 0.004), (sx+side*0.017, 1.05, 0.008), (sx+side*0.020, 0.93, 0.012),
            (sx+side*0.022, 0.855, 0.014)], [.042*r, .046*r, .032*r, .027*r], low, seg=14)
    if sleeve == "long":
        m.tube([(sx+side*0.021, 0.885, 0.013), (sx+side*0.022, 0.85, 0.014)], .033*r, shirt, seg=14)
    hx = sx+side*0.022
    rings = [ring(hx, y, 0.014, a, b, 12, 2.6) for y, a, b in
             ((0.855, .022, .030), (0.82, .028, .043), (0.775, .025, .044), (0.76, .018, .040))]
    m.loft(rings, s)
    for f in range(4):
        z = -0.014+f*0.019
        ln = (0.058, 0.070, 0.067, 0.052)[3-f]
        m.tube([(hx, 0.768, z), (hx-side*0.004, 0.768-ln*0.6, z+0.002), (hx-side*0.012, 0.768-ln, z+0.003)],
               [.0095, .0088, .0072], s, seg=7)
    m.tube([(hx-side*0.012, 0.825, 0.045), (hx-side*0.022, 0.79, 0.064), (hx-side*0.026, 0.765, 0.068)],
           [.014, .011, .0085], s, seg=7)

HEAD = [(1.468, .034, .042, .040), (1.488, .070, .078, .022), (1.520, .090, .096, .010), (1.560, .103, .106, .002),
        (1.605, .110, .108, 0), (1.650, .111, .108, -.002), (1.690, .100, .100, -.006), (1.718, .078, .080, -.010),
        (1.735, .042, .044, -.012)]

def head_at(y):
    for (y0, a, b, c), (y1, d, e, f) in zip(HEAD, HEAD[1:]):
        if y0 <= y <= y1:
            t = (y-y0)/(y1-y0)
            return a+(d-a)*t, b+(e-b)*t, c+(f-c)*t
    return HEAD[-1][1:] if y > HEAD[-1][0] else HEAD[0][1:]

def head_base(m, s, k, hair, hat, female, gear):
    m.part("Head", (0, 1.44, 0))
    m.tube([(0, 1.43, -0.008), (0, 1.50, -0.004)], [.058*k*(0.85 if female else 1), .050*k*(0.85 if female else 1)], s, seg=16)
    m.loft([ring(0, y, z, rx, rz, 24, 2.3) for y, rx, rz, z in HEAD], s)
    for side in (-1, 1):
        ex = side*0.043
        m.ball(side*0.112, 1.592, -0.004, 0.014, 0.033, 0.022, s)
        m.ball(ex, 1.605, 0.1035, 0.0215, 0.0125, 0.008, WHITE)
        m.ball(ex, 1.605, 0.1105, 0.0095, 0.0105, 0.004, "#3a2012")
        m.ball(ex, 1.605, 0.1142, 0.0042, 0.0048, 0.002, "#0c0806", sub_=0)
        m.ball(ex+0.004, 1.609, 0.1162, 0.0022, 0.0022, 0.001, WHITE, sub_=0)
        m.tube([(ex-0.023, 1.608, 0.108), (ex, 1.6195, 0.113), (ex+0.023, 1.608, 0.108)], 0.0036, "#5a3020", seg=5)
        m.tube([(side*0.016, 1.632, 0.111), (side*0.043, 1.641, 0.114), (side*0.070, 1.633, 0.104)],
               [.0058, .0062 if not female else .0042, .0035], hair, seg=6)
    m.tube([(0, 1.615, 0.103), (0, 1.585, 0.117), (0, 1.562, 0.129)], [.0075, .010, .013], s, seg=8)
    for side in (-1, 1):
        m.ball(side*0.012, 1.557, 0.117, 0.010, 0.0085, 0.009, s, sub_=0)
    lip = "#b5525a" if female else "#8f4a40"
    m.tube([(-0.030, 1.527, 0.099), (-0.010, 1.531, 0.109), (0.010, 1.531, 0.109), (0.030, 1.527, 0.099)],
           [.003, .006, .006, .003], lip, seg=6)
    m.tube([(-0.026, 1.523, 0.099), (0, 1.516, 0.108), (0.026, 1.523, 0.099)], [.003, .0075, .003], lip, seg=6)
    # hair: shell with a hairline that is high at the front and low at the back
    n, rows = 28, 6
    hr = []
    for j in range(rows+1):
        t = j/rows
        out = []
        for i in range(n):
            a = 2*math.pi*i/n
            fr, bk = max(0, math.sin(a)), max(0, -math.sin(a))
            base = 1.622 + (0.072 if not female else 0.066)*fr**0.6 - 0.092*bk
            y = base+(1.748-base)*t
            rx, rz, cz = head_at(min(y, 1.735))
            pad = 0.009+0.006*math.sin(t*math.pi)+(0.008 if y > 1.69 else 0)
            shrink = 1 if j < rows else 0.15
            c, sn = math.cos(a), math.sin(a)
            out.append(((rx+pad)*shrink*math.copysign(abs(c)**0.87, c), y,
                        cz+(rz+pad)*shrink*math.copysign(abs(sn)**0.87, sn)))
        hr.append(out)
    m.loft(hr, hair, cap=False)
    if not female and hat is None:
        for i in range(-3, 4):
            x = i*0.024
            m.tube([(x, 1.700, 0.095-abs(i)*0.006), (x+0.014, 1.758-abs(i)*0.005, 0.055), (x+0.022, 1.745, -0.03)],
                   [.010, .016, .009], hair, seg=6)
    if female:
        if "braid" in gear:
            for i in range(10):
                m.ball(0.06+i*0.008+(0.008 if i % 2 else -0.008), 1.56-i*0.043, -0.115+max(0, i-4)*0.040,
                       0.030-i*0.0012, 0.031, 0.028-i*0.001, hair)
            m.ball(0.14, 1.13, 0.13, 0.016, 0.022, 0.016, "#c4272d", sub_=0)
        elif "longhair" in gear:
            m.loft([ring(0, y, z, rx, rz, 18, 2.4) for y, rx, rz, z in
                    ((1.40, .10, .030, -.118), (1.48, .135, .042, -.105), (1.58, .128, .052, -.075), (1.65, .112, .07, -.04))], hair)
            for side in (-1, 1):
                m.tube([(side*0.105, 1.66, 0.03), (side*0.125, 1.57, 0.012), (side*0.118, 1.45, 0.045)], [.02, .028, .012], hair, seg=8)
        else:
            m.ball(0, 1.605, -0.135, 0.062, 0.060, 0.050, hair, sub_=2)
        for side in (-1, 1):
            m.ball(side*0.122, 1.556, 0.004, 0.008, 0.010, 0.008, GOLD, sub_=0)

def human(name, skin="mid", shirt=BLUE, pants=NAVY, shoes=BLACK, hair="#1b130f", hat=None, hatc=NAVY,
          belt=BLACK, female=False, bulk=1.0, gear=(), sleeve="short", pose="stand"):
    m = Model(name)
    m.round_min = 0.09
    s = SKIN[skin]
    k = bulk
    body_base(m, s, k, shirt, pants, shoes, belt, female, gear)
    front = 0.120*k
    for i in range(5):
        m.box(0, 1.08+i*0.07, front, 0.018, 0.018, 0.01, GOLD if shirt in (KHAKI, BLUE, NAVY) else "#777b82")
    for side in (-1, 1):
        m.box(side*0.11*k, 1.27, front, 0.12, 0.10, 0.012, shirt)
        m.box(side*0.11*k, 1.325, front+0.004, 0.125, 0.026, 0.016, KHAKI_D if shirt == KHAKI else shirt)
        m.box(side*0.11*k, 1.323, front+0.015, 0.014, 0.014, 0.008, GOLD)
        m.box(side*0.055, 1.425, front-0.008, 0.085, 0.045, 0.028, shirt if shirt != NAVY else BLUE, r=(0, 0, -side*24))
    # arms
    for side, tag in ((-1, "R"), (1, "L")):
        sx = side*(0.245 if not female else 0.222)*k
        aw = 0.11*(k**1.6)
        arm(m, side, tag, sx, aw, k, s, shirt, sleeve)
        if "watch" in gear and side == 1:
            m.tube([(sx+side*0.021, 0.875, 0), (sx+side*0.022, 0.85, 0)], aw*0.42, BLACK, seg=12)
        if "epaulette" in gear:
            m.part("Torso")
            m.box(side*0.17*k, 1.437, 0, 0.11, 0.016, 0.07, KHAKI_D if shirt == KHAKI else NAVY, r=(0, 0, -side*9))
            for st in range(3):
                m.ball(side*(0.14+st*0.028)*k, 1.449, 0, 0.009, 0.006, 0.009, GOLD, sub_=0)
        if "badge" in gear:
            m.part(f"Arm_{tag}")
            m.box(sx+side*(aw/2+0.006), 1.29, 0, 0.012, 0.085, 0.07, "#c4272d")
            m.box(sx+side*(aw/2+0.014), 1.29, 0, 0.008, 0.035, 0.035, GOLD)
    head_base(m, s, k, hair, hat, female, gear)
    if "mask" in gear:
        m.loft([ring(0, y, z, rx, rz, 18, 2.3) for y, rx, rz, z in
                ((1.478, .066, .078, .030), (1.515, .098, .108, .008), (1.572, .108, .118, .004))], "#9fd4e8", cap=False)
        for side in (-1, 1):
            m.tube([(side*0.102, 1.565, 0.035), (side*0.116, 1.60, -0.005)], 0.003, WHITE, seg=4)
    # hats
    if hat == "peaked":
        m.cyl(0, 1.737, 0, 0.130, 0.04, BLACK, seg=16)
        m.cyl(0, 1.785, 0, 0.135, 0.06, hatc, seg=16, r2=0.158)
        m.cyl(0, 1.822, 0, 0.158, 0.018, hatc, seg=16, r2=0.13)
        m.box(0, 1.722, 0.145, 0.19, 0.016, 0.085, BLACK, r=(12, 0, 0))
        m.cyl(0, 1.78, 0.150, 0.026, 0.012, GOLD, axis="z", seg=10)
    elif hat == "beret":
        m.cyl(0, 1.74, 0, 0.132, 0.028, BLACK)
        m.ball(0.025, 1.765, 0, 0.155, 0.05, 0.145, hatc)
        m.cyl(-0.05, 1.765, 0.132, 0.022, 0.018, GOLD, axis="z", seg=10)
    elif hat == "cap":
        m.box(0, 1.755, -0.005, 0.248, 0.065, 0.235, hatc)
        m.box(0, 1.795, -0.01, 0.19, 0.03, 0.18, hatc)
        m.box(0, 1.73, 0.148, 0.17, 0.02, 0.10, hatc)
        m.box(0, 1.763, 0.116, 0.06, 0.035, 0.01, WHITE)
    elif hat == "turban":
        for i, (w, y) in enumerate([(0.29, 1.725), (0.31, 1.763), (0.29, 1.802), (0.23, 1.838)]):
            m.box(0, y, -0.01, w, 0.05, w*0.95, hatc if i % 2 == 0 else "#7d8f6a", r=(0, i*14-20, 0))
        m.box(0.02, 1.79, 0.135, 0.08, 0.14, 0.03, "#a23b3b", r=(0, 0, -30))
    elif hat == "helmet":
        m.ball(0, 1.70, -0.01, 0.158, 0.125, 0.158, hatc, sub_=1)
        m.cyl(0, 1.675, -0.01, 0.160, 0.03, hatc)
        for side in (-1, 1):
            m.box(side*0.135, 1.59, -0.01, 0.028, 0.15, 0.13, hatc)
            m.box(side*0.085, 1.505, 0.07, 0.02, 0.10, 0.02, WHITE, r=(0, 0, side*35))
        m.box(0, 1.463, 0.105, 0.13, 0.038, 0.035, WHITE)
        if hatc == WHITE:
            m.cyl(0, 1.735, 0.145, 0.026, 0.02, GOLD, axis="z", seg=10)
    elif hat == "nurse":
        m.box(0, 1.765, 0.035, 0.20, 0.065, 0.085, WHITE)
        m.box(0, 1.77, 0.08, 0.018, 0.045, 0.006, "#1667c9")
        m.box(0, 1.77, 0.081, 0.045, 0.018, 0.006, "#1667c9")
    # face extras
    fz = 0.112
    if "moustache" in gear:
        for side in (-1, 1):
            m.box(side*0.032, 1.536, fz+0.012, 0.066, 0.026, 0.022, hair, r=(0, 0, -side*12))
    if "bigmoustache" in gear:
        for side in (-1, 1):
            m.box(side*0.055, 1.53, fz+0.016, 0.11, 0.038, 0.028, "#b9bcc2", r=(0, 0, -side*8))
            m.box(side*0.112, 1.553, fz+0.012, 0.028, 0.045, 0.025, "#b9bcc2", r=(0, 0, -side*25))
    if "beard" in gear:
        bc = "#b9bcc2" if "bigmoustache" in gear else "#2a1d16"
        m.box(0, 1.485, 0.085, 0.16, 0.05, 0.075, bc)
        for side in (-1, 1):
            m.box(side*0.105, 1.53, 0.055, 0.035, 0.10, 0.11, bc)
    if "glasses" in gear:
        for side in (-1, 1):
            for dy in (-0.028, 0.028):
                m.box(side*0.055, 1.605+dy, fz+0.022, 0.078, 0.011, 0.011, "#3b2b20")
            for dx in (-0.038, 0.038):
                m.box(side*0.055+dx, 1.605, fz+0.022, 0.011, 0.062, 0.011, "#3b2b20")
            m.box(side*0.122, 1.612, 0.06, 0.01, 0.012, 0.13, "#3b2b20")
        m.box(0, 1.612, fz+0.025, 0.035, 0.01, 0.01, "#3b2b20")
    # uniform & accessories
    m.part("Torso")
    if "idcard" in gear:
        for side in (-1, 1):
            m.bar((side*0.07, 1.43, front+0.006), (side*0.012, 1.25, front+0.018), 0.014, "#14285c")
        m.box(0.0, 1.195, front+0.018, 0.075, 0.095, 0.01, WHITE)
        m.box(0, 1.21, front+0.026, 0.035, 0.035, 0.005, s)
        m.box(0, 1.172, front+0.026, 0.055, 0.012, 0.005, "#c4272d")
    if "nameplate" in gear:
        m.box(-0.11*k, 1.365, front+0.006, 0.09, 0.022, 0.008, BLACK)
    if "ribbons" in gear:
        for i, c in enumerate(["#c4272d", "#2a9d4b", "#1f4fb8", "#e7b32b"]):
            m.box(0.07+i*0.026, 1.368, front+0.008, 0.025, 0.026, 0.008, c)
    if "lanyard" in gear:
        for i in range(8):
            m.box(0.19*k-i*0.014, 1.43-i*0.028, front+0.006, 0.02, 0.034, 0.016, BLACK)
    if "crossbelt" in gear:
        m.bar((0.17*k, 1.44, front), (-0.17*k, 0.99, front), 0.035, BLACK)
    if "holster" in gear:
        m.box(0.215*k, 0.90, 0.03, 0.055, 0.17, 0.09, BLACK)
        m.box(0.225*k, 1.0, 0.03, 0.04, 0.05, 0.055, "#2c2d33")
        m.box(-0.14*k, 0.955, 0.13*k, 0.07, 0.085, 0.045, BLACK)
    if "radio" in gear:
        m.box(0.15, 1.34, front+0.025, 0.055, 0.12, 0.035, BLACK)
        m.cyl(0.165, 1.44, front+0.025, 0.007, 0.09, BLACK, seg=8)
        for i in range(8):
            m.torus(0.19, 1.30-i*0.027, front-0.01, 0.016, 0.005, BLACK, axis="y", seg=8, side=4)
    if "stethoscope" in gear:
        for side in (-1, 1):
            m.bar((side*0.07, 1.445, front-0.005), (side*0.085, 1.29, front+0.022), 0.017, "#2b2e36")
            m.bar((side*0.085, 1.29, front+0.022), (side*0.02, 1.19, front+0.026), 0.017, "#2b2e36")
        m.cyl(0.02, 1.165, front+0.028, 0.03, 0.018, "#c9ccd1", axis="z", seg=14)
    if "coat" in gear:
        rows = [(0.66, .215, .140), (0.90, .212, .132), (1.02, .186, .122), (1.20, .212, .136), (1.34, .238, .132), (1.425, .222, .112)]
        rings = []
        for y, rx, rz in rows:
            a0, a1 = math.pi/2+0.34, math.pi/2+2*math.pi-0.34
            rings.append([(rx*k*math.copysign(abs(math.cos(a))**0.8, math.cos(a)), y, rz*k*math.copysign(abs(math.sin(a))**0.8, math.sin(a)))
                          for a in (a0+(a1-a0)*i/22 for i in range(23))])
        for lo, hi in zip(rings, rings[1:]):
            for i in range(22):
                mid = (0, (lo[i][1]+hi[i][1])/2, 0)
                m._oriented([lo[i], lo[i+1], hi[i+1], hi[i]], mid, WHITE, False)
        for side in (-1, 1):
            m.box(side*0.078, 1.32, front+0.022, 0.050, 0.19, 0.012, "#dfe3e6", r=(0, 0, -side*18))
            m.box(side*0.12, 0.84, 0.135*k, 0.085, 0.085, 0.012, "#dfe3e6")
    if "redtrim" in gear:
        for side in (-1, 1):
            m.box(side*0.055, 1.425, front+0.01, 0.09, 0.014, 0.012, "#c4272d", r=(0, 0, -side*24))
            m.part("Arm_R" if side < 0 else "Arm_L")
            m.box(side*0.255*k, 1.135, 0, 0.125, 0.018, 0.135, "#c4272d")
            m.part("Torso")
    if "crosspatch" in gear:
        m.box(0.11, 1.27, front+0.012, 0.022, 0.07, 0.008, "#1667c9")
        m.box(0.11, 1.27, front+0.013, 0.07, 0.022, 0.008, "#1667c9")
    if "vest" in gear:
        for side in (-1, 1):
            m.box(side*0.125, 1.21, front+0.004, 0.105, 0.42, 0.014, NAVY)
            m.box(side*0.125, 1.21, front+0.016, 0.04, 0.42, 0.008, "#d8f03a")
        for y in (1.06, 1.12):
            m.box(0, y, 0.002, 0.402*k, 0.028, 0.245*k, "#d8f03a" if y < 1.1 else "#cfd3d8")
        m.box(0, 1.21, -front-0.004, 0.36, 0.42, 0.014, NAVY)
        m.text(0, 1.28, -front-0.014, 0.30, 0.09, "TRAFFIC", face="-z", bg=NAVY, fg="#d8f03a")
    if "medbag" in gear or "satchel" in gear:
        bc = BLACK
        m.bar((-0.18, 1.45, front), (0.19, 0.98, front+0.01), 0.035, bc)
        m.bar((-0.18, 1.45, -front), (0.19, 0.98, -front), 0.035, bc)
        m.box(0.245*k, 0.91, 0.08, 0.13, 0.17, 0.12, "#24252b")
        m.box(0.245*k, 0.96, 0.145, 0.11, 0.055, 0.012, "#c4272d")
    if "gamcha" in gear:
        m.box(0.155, 1.455, 0, 0.11, 0.035, 0.27, "#c4272d")
        for row in range(10):
            for col in range(3):
                m.box(0.12+col*0.033, 1.415-row*0.045, front+0.018, 0.033, 0.045, 0.02,
                      "#c4272d" if (row+col) % 2 == 0 else WHITE, b=0)
    if "jacket" in gear:
        for side in (-1, 1):
            m.loft([ring(side*0.135, y, 0, rx, rz, 14, 3) for y, rx, rz in ((0.98, .078, .122), (1.2, .095, .130), (1.36, .102, .128), (1.43, .075, .10))], BLACK)
            m.box(side*0.205, 1.24, front+0.018, 0.02, 0.36, 0.012, "#c4272d")
            m.box(side*0.18, 1.24, front+0.018, 0.012, 0.36, 0.012, WHITE)
            m.part("Arm_R" if side < 0 else "Arm_L")
            m.box(side*0.33, 1.20, 0, 0.012, 0.34, 0.045, "#c4272d")
            m.part("Torso")
        m.box(0, 1.20, -0.11, 0.3, 0.46, 0.035, BLACK)
    if "waistcoat" in gear:
        for side in (-1, 1):
            m.loft([ring(side*0.13, y, 0, rx, rz, 14, 3) for y, rx, rz in ((0.98, .072, .122), (1.2, .088, .130), (1.36, .098, .126), (1.42, .07, .10))], "#6d6a58")
            for i in range(5):
                m.box(side*0.064, 1.04+i*0.07, front+0.016, 0.012, 0.05, 0.01, "#8c3b3b")
        m.box(0, 1.19, -0.11, 0.28, 0.44, 0.04, "#6d6a58")
        m.box(0, 0.82, 0, 0.40, 0.22, 0.235, shirt)
    if "skirt" in gear:
        m.loft([ring(0, y, 0, rx, rz, 20, 2.3) for y, rx, rz in
                ((0.98, .180, .112), (0.89, .208, .126), (0.74, .215, .130), (0.57, .228, .138))], shirt, cap=False)
    if "saree" in gear:
        rings = [ring(0, y, 0, rx, rz, 36, 2.2) for y, rx, rz in
                 ((0.99, .178, .112), (0.88, .205, .128), (0.6, .205, .130), (0.3, .225, .145), (0.10, .245, .160))]
        for r in rings[2:]:
            for i in range(0, 36, 2):
                if r[i][2] > 0.02:
                    r[i] = (r[i][0]*0.94, r[i][1], r[i][2]*0.90)
        m.loft(rings, pants)
        m.loft([ring(0, y, 0, .249, .164, 36, 2.2) for y in (0.10, 0.14)], GOLD, cap=False)
        path = [(-0.15, 0.98, front+0.012), (-0.07, 1.12, front+0.02), (0.04, 1.27, front+0.026), (0.13, 1.40, front+0.004), (0.15, 1.47, -0.02), (0.14, 1.38, -front-0.012), (0.14, 1.02, -front-0.03)]
        for (x0, y0, z0), (x1, y1, z1) in zip(path, path[1:]):
            m.face([(x0-.065, y0+.02, z0), (x0+.065, y0-.04, z0), (x1+.065, y1-.04, z1), (x1-.065, y1+.02, z1)], pants)
            m.tube([(x0+.065, y0-.04, z0), (x1+.065, y1-.04, z1)], .006, GOLD, seg=5)
        m.cyl(0, 1.655, fz+0.008, 0.01, 0.006, "#c4272d", axis="z", seg=8)
    if "keys" in gear:
        m.torus(-0.19, 0.93, 0.12, 0.028, 0.006, "#c9ccd1", seg=10, side=4)
        for i in range(3):
            m.box(-0.2+i*0.014, 0.87, 0.12, 0.009, 0.075, 0.008, "#c9ccd1")
    if "whistle" in gear:
        m.bar((-0.06, 1.43, front+0.008), (0, 1.22, front+0.02), 0.01, BLACK)
        m.bar((0.06, 1.43, front+0.008), (0, 1.22, front+0.02), 0.01, BLACK)
        m.cyl(0, 1.20, front+0.025, 0.02, 0.055, "#2456b0", axis="x", seg=10)
    if "earpiece" in gear:
        m.part("Head")
        m.box(-0.14, 1.60, 0.0, 0.025, 0.045, 0.035, BLACK)
        for i in range(9):
            m.torus(-0.145, 1.56-i*0.02, -0.045, 0.012, 0.004, BLACK, axis="y", seg=8, side=4)
    # hand-held items
    hx = 0.29*k
    if "baton" in gear:
        m.part("Arm_R"); m.cyl(-hx, 0.55, 0.05, 0.018, 0.55, "#4a2a14", seg=10)
        m.cyl(-hx, 0.81, 0.05, 0.024, 0.06, BLACK, seg=10)
    if "torch" in gear:
        m.part("Arm_R"); m.cyl(-hx, 0.77, 0.10, 0.03, 0.18, BLACK, axis="z")
        m.cyl(-hx, 0.77, 0.215, 0.048, 0.06, BLACK, axis="z")
        m.cyl(-hx, 0.77, 0.248, 0.038, 0.012, "#ffe680", axis="z", glow=True)
    if "stopsign" in gear:
        m.part("Arm_L"); m.cyl(hx+0.04, 0.78, 0.07, 0.015, 1.5, "#d7d9dc", seg=8)
        m.cyl(hx+0.04, 1.62, 0.07, 0.18, 0.025, "#d4222a", axis="z", seg=8)
        m.text(hx+0.04, 1.62, 0.085, 0.27, 0.13, "STOP", bg="#d4222a")
        m.text(hx+0.04, 1.62, 0.055, 0.27, 0.13, "रुकिए", face="-z", bg="#d4222a")
    if "firstaid" in gear:
        m.part("Arm_R"); m.box(-hx-0.03, 0.62, 0.02, 0.13, 0.24, 0.32, "#c8252c")
        m.box(-hx-0.03, 0.755, 0.02, 0.035, 0.035, 0.13, BLACK)
        for w, h in ((0.035, 0.12), (0.12, 0.035)):
            m.box(-hx-0.098, 0.62, 0.02, 0.008, h, w, WHITE)
    if "clipboard" in gear:
        m.part("Arm_L"); m.box(hx+0.0, 0.86, 0.075, 0.03, 0.28, 0.2, "#1f3f78", r=(14, 0, 0))
        m.box(hx-0.018, 0.855, 0.078, 0.008, 0.23, 0.16, WHITE, r=(14, 0, 0))
    m.normalize(height=1.70)
    return m

def patient():
    """Lying patient on a thin mat so he can be placed on the stretcher."""
    m = Model("CHR_Patient_01")
    m.round_min = 0.08
    s = SKIN["mid"]
    gown = "#9fd3d0"
    m.part("Torso", (0, 0, 0))
    m.box(0, 0.13, 0.12, 0.44, 0.22, 0.55, gown)
    m.box(0, 0.14, -0.23, 0.40, 0.2, 0.18, gown)
    for side, tag in ((-1, "R"), (1, "L")):
        m.part(f"Leg_{tag}", (side*0.11, 0.12, -0.3))
        m.box(side*0.11, 0.11, -0.47, 0.17, 0.18, 0.34, "#7fbab8")
        m.box(side*0.11, 0.09, -0.77, 0.14, 0.15, 0.30, "#7fbab8")
        m.box(side*0.11, 0.13, -0.96, 0.12, 0.2, 0.09, s)
        for t in range(5):
            m.box(side*(0.07+t*0.02), 0.245, -0.96, 0.018, 0.04, 0.04, s)
        m.part(f"Arm_{tag}", (side*0.27, 0.14, 0.35))
        m.box(side*0.285, 0.12, 0.25, 0.11, 0.12, 0.28, gown)
        m.box(side*0.29, 0.09, -0.02, 0.09, 0.09, 0.29, s)
        m.box(side*0.29, 0.08, -0.21, 0.08, 0.06, 0.09, s)
        for f in range(4):
            m.box(side*(0.262+f*0.019), 0.07, -0.285, 0.017, 0.04, 0.06, s)
    m.part("Head", (0, 0.13, 0.42))
    m.box(0, 0.14, 0.45, 0.11, 0.1, 0.08, s)
    m.box(0, 0.16, 0.60, 0.23, 0.22, 0.24, s)
    for side in (-1, 1):
        m.box(side*0.052, 0.272, 0.615, 0.05, 0.008, 0.012, "#2a170d")
        m.box(side*0.055, 0.272, 0.65, 0.065, 0.01, 0.015, "#1b130f")
        m.box(side*0.122, 0.15, 0.6, 0.03, 0.04, 0.06, s)
    m.box(0, 0.285, 0.57, 0.035, 0.03, 0.055, s)
    m.box(0, 0.17, 0.725, 0.245, 0.23, 0.05, "#1b130f")
    m.box(0, 0.27, 0.69, 0.245, 0.03, 0.07, "#1b130f")
    # oxygen mask + tube, ECG pads, blanket
    m.box(0, 0.29, 0.515, 0.085, 0.05, 0.085, "#cdeefa")
    m.bar((0, 0.31, 0.50), (0.2, 0.25, 0.35), 0.014, "#4cb6d6")
    m.bar((0.2, 0.25, 0.35), (0.3, 0.05, 0.1), 0.014, "#4cb6d6")
    for x, z in ((-0.1, 0.27), (0.1, 0.27), (0.08, 0.05)):
        m.cyl(x, 0.247, z, 0.025, 0.012, "#f4f4f0", seg=10)
        m.cyl(x, 0.257, z, 0.008, 0.012, "#c4272d", seg=8)
    m.part("Blanket", (0, 0, -0.45))
    for i in range(8):
        m.box(0, 0.228, -0.12-i*0.1, 0.44, 0.04, 0.1, "#2f6fc4" if i else "#f4f4f0")
    for side in (-1, 1):
        m.box(side*0.215, 0.13, -0.47, 0.035, 0.2, 0.8, "#2f6fc4")
    m.normalize()
    return m

def cow():
    m = Model("CHR_Animal_Cow_01")
    m.round_min = 0.12
    W_, BR, HORN = "#f1ede4", "#232124", "#d9c9a3"
    m.box(0, 0.98, -0.1, 0.62, 0.66, 1.42, W_)
    for x, y, z, w, h, d in ((0.3, 1.05, 0.2, 0.05, 0.42, 0.5), (-0.3, 0.9, -0.45, 0.05, 0.4, 0.45),
                             (0.0, 1.31, -0.35, 0.5, 0.04, 0.55), (0.3, 1.12, -0.6, 0.05, 0.28, 0.3)):
        m.box(x, y, z, w, h, d, BR)
    m.box(0, 1.36, 0.32, 0.3, 0.18, 0.34, BR)
    for x in (-0.21, 0.21):
        for z, tag in ((0.45, "F"), (-0.65, "R")):
            m.part(f"Leg_{tag}{'L' if x > 0 else 'R'}", (x, 0.75, z))
            m.box(x, 0.56, z, 0.17, 0.42, 0.2, BR if tag == "R" else W_)
            m.box(x, 0.23, z, 0.12, 0.36, 0.13, W_)
            m.box(x, 0.045, z+0.015, 0.14, 0.09, 0.17, "#2b2320")
    m.part("Body")
    m.box(0, 0.60, -0.35, 0.3, 0.14, 0.34, "#d99a8f")
    m.part("Head", (0, 1.2, 0.6))
    m.box(0, 1.25, 0.72, 0.3, 0.34, 0.34, W_)
    m.box(0, 1.45, 0.95, 0.34, 0.38, 0.3, BR)
    m.box(0, 1.32, 1.14, 0.25, 0.2, 0.18, "#d9a08f")
    m.box(0, 1.53, 1.105, 0.09, 0.2, 0.02, W_)
    for s in (-1, 1):
        m.box(s*0.11, 1.52, 1.102, 0.05, 0.045, 0.015, "#15161a")
        m.box(s*0.065, 1.34, 1.232, 0.035, 0.03, 0.01, "#5a2f2a")
        m.box(s*0.27, 1.50, 0.9, 0.22, 0.1, 0.06, BR, r=(0, 0, -s*18))
        m.bar((s*0.12, 1.63, 0.92), (s*0.2, 1.78, 0.92), 0.06, HORN)
        m.bar((s*0.2, 1.78, 0.92), (s*0.17, 1.88, 0.96), 0.04, HORN)
    m.part("Tail", (0, 1.25, -0.82))
    m.bar((0, 1.25, -0.82), (0, 0.55, -0.94), 0.05, W_)
    m.box(0, 0.46, -0.95, 0.1, 0.2, 0.1, "#3a2a20")
    m.normalize()
    return m

def all_characters():
    H = human
    U = ("epaulette", "badge", "nameplate", "holster")
    return [
        H("CHR_Police_01", shirt=KHAKI, pants=KHAKI, hat="beret", gear=U+("moustache", "idcard", "lanyard"), belt="#5a2a1c"),
        H("CHR_Police_Lady_01", skin="light", shirt=KHAKI, pants=KHAKI, hat="beret", female=True, gear=U+("braid", "lanyard")),
        H("CHR_Police_Traffic_01", shirt=WHITE, pants=WHITE, hat="helmet", hatc=WHITE, sleeve="long", gear=("vest", "stopsign", "holster", "whistle")),
        H("CHR_Police_Inspector_01", shirt=KHAKI, pants=KHAKI, hat="peaked", hatc="#8a7440", bulk=1.12, gear=U+("moustache", "ribbons", "lanyard"), belt="#5a2a1c"),
        H("CHR_Police_HomeGuard_01", shirt=KHAKI, pants=KHAKI, hat="cap", hatc=KHAKI, gear=U+("baton", "lanyard", "whistle")),
        H("CHR_Security_01", shirt=BLUE, pants=BLUE, hat="peaked", gear=("epaulette", "badge", "holster", "crossbelt", "idcard", "baton", "nameplate")),
        H("CHR_Security_Hospital_01", shirt="#c8cdd4", pants="#34363d", hat="cap", hatc="#6c7078", gear=("idcard", "crosspatch", "epaulette", "nameplate")),
        H("CHR_Security_Lady_01", skin="light", shirt=BLUE, pants=NAVY, hat="peaked", female=True, gear=("braid", "epaulette", "idcard", "holster", "crossbelt")),
        H("CHR_Security_Gate_01", shirt=NAVY, pants=NAVY, hat="peaked", gear=("epaulette", "torch", "whistle", "keys", "holster", "nameplate", "watch")),
        H("CHR_Security_Bouncer_01", skin="mid", shirt="#1b1c21", pants="#24252b", bulk=1.28, gear=("earpiece", "beard", "watch")),
        H("CHR_Driver_01", shirt=KHAKI, pants=KHAKI, hat="peaked", gear=("radio", "epaulette", "badge", "nameplate"), belt="#8c2f22"),
        H("CHR_Driver_ChachaTurbo_01", shirt="#e9dfc6", pants="#7a5638", hat="turban", hatc="#8ea07a", sleeve="long", bulk=1.12, gear=("waistcoat", "bigmoustache", "beard", "glasses", "watch", "sandal")),
        H("CHR_Driver_RajuRapid_01", skin="light", shirt=WHITE, pants="#2b5c99", shoes=WHITE, hat="cap", hatc="#c4272d", sleeve="long", gear=("jacket", "watch")),
        H("CHR_Driver_Lady_01", skin="light", shirt=WHITE, pants=NAVY, hat="cap", hatc=NAVY, female=True, gear=("braid", "medbag", "crosspatch", "idcard", "redtrim")),
        H("CHR_Driver_AutoWala_01", shirt="#8fb1cf", pants="#3a3b40", sleeve="long", gear=("gamcha", "watch", "sandal", "moustache", "beard", "keys")),
        H("CHR_Paramedic_01", shirt=WHITE, pants=NAVY, hat="cap", hatc=BLUE, gear=("medbag", "firstaid", "crosspatch", "redtrim", "nameplate")),
        H("CHR_Doctor_Simran_01", skin="light", shirt=WHITE, pants=WHITE, shoes=WHITE, female=True, gear=("longhair", "stethoscope", "idcard", "redtrim")),
        H("CHR_Doctor_01", shirt="#a9bacb", pants="#23252e", sleeve="long", gear=("coat", "stethoscope", "idcard", "clipboard", "beard")),
        H("CHR_Nurse_01", skin="light", shirt=WHITE, pants=WHITE, shoes=WHITE, female=True, hat="nurse", gear=("skirt", "redtrim", "idcard")),
        H("CHR_WardBoy_01", shirt="#2459a6", pants="#1d4788", gear=("idcard", "watch")),
        H("CHR_Doctor_KGMU_01", shirt="#cfd9e6", pants="#23252e", sleeve="long", gear=("coat", "stethoscope", "idcard", "mask")),
        H("CHR_Nurse_KGMU_01", skin="light", shirt="#4f9fd6", pants="#3f8ac0", shoes=WHITE, female=True, hat="nurse", gear=("idcard", "mask")),
        patient(),
        cow(),
        H("CHR_Public_Man_01", shirt="#8aa63a", pants="#355d91", gear=("watch",)),
        H("CHR_Public_Woman_01", skin="light", shirt="#d6356b", pants="#e8792b", female=True, gear=("saree", "sandal")),
        H("CHR_Public_Youth_01", shirt="#c8412f", pants="#2f3440", shoes=WHITE, gear=("satchel",)),
        H("CHR_Public_Vendor_01", skin="deep", shirt="#f0e6d2", pants="#8a6a46", hat="turban", hatc="#d4482f", gear=("gamcha", "moustache", "sandal")),
        H("CHR_Public_Rider_01", shirt="#a8905a", pants="#2c4c80", hat="helmet", hatc="#26272c", sleeve="short", gear=("watch",)),
    ]
