"""Shared voxel/low-poly model builder. Authoring space: X right, Y up, Z forward (+Z = front). Units = metres."""
import math, os
import bpy
from PIL import Image, ImageDraw, ImageFont

ATLAS = 1024
SW = 32  # swatch size in px
FONT_EN = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_HI = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"

def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])

def rot(p, r):
    """Euler rotation (degrees) X then Y then Z."""
    x, y, z = p
    rx, ry, rz = [math.radians(v) for v in r]
    y, z = y*math.cos(rx)-z*math.sin(rx), y*math.sin(rx)+z*math.cos(rx)
    x, z = x*math.cos(ry)+z*math.sin(ry), -x*math.sin(ry)+z*math.cos(ry)
    x, y = x*math.cos(rz)-y*math.sin(rz), x*math.sin(rz)+y*math.cos(rz)
    return (x, y, z)

class Model:
    def __init__(self, name, bevel=True):
        self.name = name
        self.colors = []          # palette
        self.texts = []           # (rect_px, lines, fg, bg)
        self.parts = {}           # name -> dict
        self.shelf = [4, 260, 0]  # x, y, row height (text area of atlas)
        self.bevel_on = bevel
        self.round_min = None
        self.part("Body", (0, 0, 0))

    def part(self, name, pivot=None):
        if name not in self.parts:
            self.parts[name] = {"pivot": pivot or (0, 0, 0), "faces": []}
        self.cur = name
        return self

    def _uv(self, color):
        if color not in self.colors:
            self.colors.append(color)
        i = self.colors.index(color)
        assert i < 32*8, "palette full"
        u = ((i % 32)*SW + SW/2) / ATLAS
        v = 1 - ((i // 32)*SW + SW/2) / ATLAS
        d = 6/ATLAS
        return [(u-d, v-d), (u+d, v-d), (u+d, v+d), (u-d, v+d)]

    def face(self, pts, color, glow=False, uvs=None):
        if uvs is None:
            sw = self._uv(color)
            uvs = [sw[i % 4] for i in range(len(pts))]
        self.parts[self.cur]["faces"].append((pts, uvs, glow, color))

    def _oriented(self, pts, centre, color, glow):
        """Add face, flipping winding so the normal points away from centre (convex solids)."""
        a, b, c = pts[0], pts[1], pts[2]
        u, v = sub(b, a), sub(c, a)
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        m = [sum(p[i] for p in pts)/len(pts)-centre[i] for i in range(3)]
        if n[0]*m[0]+n[1]*m[1]+n[2]*m[2] < 0:
            pts = pts[::-1]
        self.face(pts, color, glow)

    # ---------- primitives ----------
    def box(self, x, y, z, w, h, d, color, b=None, r=None, glow=False):
        """Chamfered box centred at x,y,z (44 tris); b=0 gives a plain 12-tri box."""
        hw, hh, hd = w/2, h/2, d/2
        if b is None:
            b = min(w, h, d)*0.14 if self.bevel_on else 0
        def T(p):
            if r: p = rot(p, r)
            return add(p, (x, y, z))
        C = (x, y, z)
        S = (-1, 1)
        if b > 0 and self.round_min and min(w, h, d) >= self.round_min:
            rad = min(min(w, h, d)*0.22, min(w, h, d)/2)
            half = (hw, hh, hd)
            def vert(p):
                core = [max(-(half[i]-rad), min(half[i]-rad, p[i])) for i in range(3)]
                dv = [p[i]-core[i] for i in range(3)]
                L = math.sqrt(sum(q*q for q in dv)) or 1
                return T(tuple(core[i]+dv[i]/L*rad for i in range(3)))
            steps = lambda h_: [-h_, -h_+rad, h_-rad, h_]
            for axis in range(3):
                i1, i2 = [i for i in range(3) if i != axis]
                for a in S:
                    g1, g2 = steps(half[i1]), steps(half[i2])
                    for u in range(3):
                        for v in range(3):
                            quad = []
                            for du, dv_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
                                p = [0, 0, 0]
                                p[axis] = a*half[axis]; p[i1] = g1[u+du]; p[i2] = g2[v+dv_]
                                quad.append(vert(p))
                            self._oriented(quad, C, color, glow)
            return self
        if b <= 0:
            V = {(i, j, k): T((i*hw, j*hh, k*hd)) for i in S for j in S for k in S}
            for a in S:
                self._oriented([V[a,-1,-1], V[a,1,-1], V[a,1,1], V[a,-1,1]], C, color, glow)
                self._oriented([V[-1,a,-1], V[1,a,-1], V[1,a,1], V[-1,a,1]], C, color, glow)
                self._oriented([V[-1,-1,a], V[1,-1,a], V[1,1,a], V[-1,1,a]], C, color, glow)
            return self
        X = {(i, j, k): T((i*hw, j*(hh-b), k*(hd-b))) for i in S for j in S for k in S}
        Y = {(i, j, k): T((i*(hw-b), j*hh, k*(hd-b))) for i in S for j in S for k in S}
        Z = {(i, j, k): T((i*(hw-b), j*(hh-b), k*hd)) for i in S for j in S for k in S}
        for a in S:
            self._oriented([X[a,-1,-1], X[a,1,-1], X[a,1,1], X[a,-1,1]], C, color, glow)
            self._oriented([Y[-1,a,-1], Y[1,a,-1], Y[1,a,1], Y[-1,a,1]], C, color, glow)
            self._oriented([Z[-1,-1,a], Z[1,-1,a], Z[1,1,a], Z[-1,1,a]], C, color, glow)
        for i in S:
            for j in S:
                self._oriented([X[i,j,-1], X[i,j,1], Y[i,j,1], Y[i,j,-1]], C, color, glow)
                self._oriented([Y[-1,i,j], Y[1,i,j], Z[1,i,j], Z[-1,i,j]], C, color, glow)
                self._oriented([X[i,-1,j], X[i,1,j], Z[i,1,j], Z[i,-1,j]], C, color, glow)
                for k in S:
                    self._oriented([X[i,j,k], Y[i,j,k], Z[i,j,k]], C, color, glow)
        return self

    def cyl(self, x, y, z, r, h, color, axis="y", seg=16, r2=None, glow=False):
        """Cylinder / frustum / cone (r2=0) centred at x,y,z."""
        r2 = r if r2 is None else r2
        def P(rad, t, a):
            c, s = math.cos(a)*rad, math.sin(a)*rad
            p = {"y": (c, t, s), "x": (t, c, s), "z": (c, s, t)}[axis]
            return add(p, (x, y, z))
        C = (x, y, z)
        A = [2*math.pi*i/seg for i in range(seg)]
        lo = [P(r, -h/2, a) for a in A]
        hi = [P(r2, h/2, a) for a in A]
        for i in range(seg):
            j = (i+1) % seg
            if r2 > 0:
                self._oriented([lo[i], lo[j], hi[j], hi[i]], C, color, glow)
            else:
                self._oriented([lo[i], lo[j], P(0, h/2, 0)], C, color, glow)
        self._oriented(lo, C, color, glow)
        if r2 > 0:
            self._oriented(hi, C, color, glow)
        return self

    def ball(self, x, y, z, rx, ry, rz, color, sub_=1, glow=False):
        """Low-poly ico sphere."""
        t = (1+5**0.5)/2
        V = [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
        F = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
             (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
        def N(p):
            l = math.sqrt(sum(q*q for q in p)); return tuple(q/l for q in p)
        tris = [[N(V[i]) for i in f] for f in F]
        for _ in range(sub_):
            new = []
            for a, b_, c in tris:
                ab, bc, ca = N(add(a, b_)), N(add(b_, c)), N(add(c, a))
                new += [[a,ab,ca],[b_,bc,ab],[c,ca,bc],[ab,bc,ca]]
            tris = new
        for tri in tris:
            pts = [(x+p[0]*rx, y+p[1]*ry, z+p[2]*rz) for p in tri]
            self._oriented(pts, (x, y, z), color, glow)
        return self

    def prism(self, pts2d, z, depth, color, plane="xy", glow=False):
        """Extrude a convex 2D polygon. plane 'xy' extrudes along Z, 'zy' along X, 'xz' along Y."""
        def P(p, t):
            u, v = p
            return {"xy": (u, v, t), "zy": (t, v, u), "xz": (u, t, v)}[plane]
        a = [P(p, z-depth/2) for p in pts2d]
        b = [P(p, z+depth/2) for p in pts2d]
        allp = a+b
        C = tuple(sum(p[i] for p in allp)/len(allp) for i in range(3))
        self._oriented(a, C, color, glow)
        self._oriented(b, C, color, glow)
        n = len(pts2d)
        for i in range(n):
            j = (i+1) % n
            self._oriented([a[i], a[j], b[j], b[i]], C, color, glow)
        return self

    def bar(self, p0, p1, t, color):
        """Square bar between two points."""
        d = sub(p1, p0)
        L = math.sqrt(sum(q*q for q in d))
        ry = math.degrees(math.atan2(d[0], d[2]))
        rx = -math.degrees(math.asin(d[1]/L))
        m = tuple((p0[i]+p1[i])/2 for i in range(3))
        return self.box(*m, t, t, L+t*0.5, color, r=(rx, ry, 0))

    def torus(self, x, y, z, R, r, color, axis="z", seg=24, side=6, glow=False):
        def P(i, j):
            a, b_ = 2*math.pi*i/seg, 2*math.pi*j/side
            rr = R + r*math.cos(b_)
            u, v, w = rr*math.cos(a), rr*math.sin(a), r*math.sin(b_)
            p = {"z": (u, v, w), "y": (u, w, v), "x": (w, v, u)}[axis]
            return add(p, (x, y, z))
        for i in range(seg):
            a = 2*math.pi*(i+.5)/seg
            u, v = R*math.cos(a), R*math.sin(a)
            c = add({"z": (u, v, 0), "y": (u, 0, v), "x": (0, v, u)}[axis], (x, y, z))
            for j in range(side):
                self._oriented([P(i,j), P(i+1,j), P(i+1,j+1), P(i,j+1)], c, color, glow)
        return self

    # ---------- smooth primitives ----------
    def loft(self, rings, color, cap=True, glow=False):
        """Skin consecutive rings (same point count). color may be a list, one per band."""
        cen = [tuple(sum(p[i] for p in r)/len(r) for i in range(3)) for r in rings]
        n = len(rings[0])
        for k in range(len(rings)-1):
            c = color[k] if isinstance(color, list) else color
            mid = tuple((cen[k][i]+cen[k+1][i])/2 for i in range(3))
            for i in range(n):
                j = (i+1) % n
                quad = [rings[k][i], rings[k][j], rings[k+1][j], rings[k+1][i]]
                uniq = []
                for p in quad:
                    if all(max(abs(p[a]-q[a]) for a in range(3)) > 1e-6 for q in uniq):
                        uniq.append(p)
                if len(uniq) >= 3:
                    self._oriented(uniq, mid, c, glow)
        if cap:
            for ring, other, c in ((rings[0], cen[1], color[0] if isinstance(color, list) else color),
                                   (rings[-1], cen[-2], color[-1] if isinstance(color, list) else color)):
                self._oriented(list(ring), other, c, glow)
        return self

    def tube(self, pts, radii, color, seg=10, cap=True):
        """Round tube through points with a radius at each."""
        def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
        def norm(a):
            l = math.sqrt(sum(q*q for q in a)) or 1
            return tuple(q/l for q in a)
        rings = []
        for k, p in enumerate(pts):
            d = norm(sub(pts[min(k+1, len(pts)-1)], pts[max(k-1, 0)]))
            ref = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
            u = norm(cross(d, ref)); v = cross(d, u)
            r = radii[k] if isinstance(radii, list) else radii
            rings.append([tuple(p[i]+r*(math.cos(a)*u[i]+math.sin(a)*v[i]) for i in range(3))
                          for a in (2*math.pi*j/seg for j in range(seg))])
        return self.loft(rings, color, cap)

    def lathe_x(self, x, y, z, profile, color, seg=32):
        """Revolve (offset_x, radius) profile around the X axis (tyres, rims)."""
        rings = [[(x+dx, y+r*math.sin(2*math.pi*j/seg), z+r*math.cos(2*math.pi*j/seg)) for j in range(seg)]
                 for dx, r in profile]
        return self.loft(rings, color, cap=True)

    # ---------- text decals ----------
    def _alloc(self, w, h):
        x, y, rh = self.shelf
        if x+w+4 > ATLAS:
            x, y, rh = 4, y+rh+8, 0
        assert y+h < ATLAS, f"atlas full in {self.name}"
        self.shelf = [x+w+8, y, max(rh, h)]
        return (x, y, w, h)

    def text(self, x, y, z, w, h, lines, face="+z", fg="#ffffff", bg="#0b6b3a", mirror=False, border=None, glow=False):
        """Readable text panel just above a surface. lines = str or list of str."""
        if isinstance(lines, str):
            lines = [lines]
        key = (tuple(lines), fg, bg, mirror, border, round(w/h, 2))
        rect = next((t[0] for t in self.texts if t[5] == key), None)
        if rect is None:
            pw = 440 if w/h >= 2.2 else 300
            ph = int(pw*h/w)
            if ph > 280:
                ph = 280; pw = int(ph*w/h)
            ph = max(ph, 24); pw = max(pw, 24)
            rect = self._alloc(pw, ph)
            self.texts.append((rect, lines, fg, bg, mirror, key, border))
        rx, ry, rw, rh = rect
        u0, u1 = rx/ATLAS, (rx+rw)/ATLAS
        v0, v1 = 1-(ry+rh)/ATLAS, 1-ry/ATLAS
        R, U = {"+z": ((1,0,0),(0,1,0)), "-z": ((-1,0,0),(0,1,0)), "+x": ((0,0,-1),(0,1,0)),
                "-x": ((0,0,1),(0,1,0)), "+y": ((1,0,0),(0,0,-1))}[face]
        def P(a, b_):
            return (x+R[0]*a*w/2+U[0]*b_*h/2, y+R[1]*a*w/2+U[1]*b_*h/2, z+R[2]*a*w/2+U[2]*b_*h/2)
        self.face([P(-1,-1), P(1,-1), P(1,1), P(-1,1)], None, glow, [(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
        return self

    # ---------- build ----------
    def atlas_image(self, path):
        im = Image.new("RGB", (ATLAS, ATLAS), "#808080")
        d = ImageDraw.Draw(im)
        for i, c in enumerate(self.colors):
            X, Y = (i % 32)*SW, (i // 32)*SW
            d.rectangle([X, Y, X+SW-1, Y+SW-1], fill=c)
        for (x, y, w, h), lines, fg, bg, mirror, _, border in self.texts:
            t = Image.new("RGB", (w, h), bg)
            td = ImageDraw.Draw(t)
            if border:
                td.rectangle([2, 2, w-3, h-3], outline=border, width=max(2, h//30))
            lh = (h*0.9)/len(lines)
            for n, line in enumerate(lines):
                runs = []
                for ch in line:
                    hi = '\u0900' <= ch <= '\u097f' or ch == '\u200d'
                    if ch == " " and runs:
                        hi = runs[-1][0]
                    if runs and runs[-1][0] == hi:
                        runs[-1][1] += ch
                    else:
                        runs.append([hi, ch])
                size = int(lh*0.85)
                while True:
                    fr = [(ImageFont.truetype(FONT_HI if hi else FONT_EN, size), txt) for hi, txt in runs]
                    total = sum(f.getlength(txt) for f, txt in fr)
                    boxes = [f.getbbox(txt, anchor="ls") for f, txt in fr]
                    top, bot = min(b[1] for b in boxes), max(b[3] for b in boxes)
                    if size <= 6 or (total <= w*0.9 and bot-top <= lh*0.92):
                        break
                    size -= 2
                cx, base = (w-total)/2, h*0.05+lh*(n+.5)-(top+bot)/2
                for f, txt in fr:
                    sw = max(3, size//9) if self.name.startswith("UI3D") else 0
                    td.text((cx, base), txt, font=f, fill=fg, anchor="ls", stroke_width=sw, stroke_fill="#101014")
                    cx += f.getlength(txt)
            if mirror:
                t = t.transpose(Image.FLIP_LEFT_RIGHT)
            im.paste(t, (x, y))
            # edge padding to stop bleeding
            im.paste(t.crop((0, 0, w, 1)).resize((w, 3)), (x, y-3))
            im.paste(t.crop((0, h-1, w, h)).resize((w, 3)), (x, y+h))
        im.save(path, optimize=True)

    def bounds(self):
        pts = [p for part in self.parts.values() for f in part["faces"] for p in f[0]]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        return lo, hi

    def normalize(self, height=None, length=None):
        """Scale to real size, then pivot = bottom centre."""
        lo, hi = self.bounds()
        s = 1.0
        if height: s = height/(hi[1]-lo[1])
        if length: s = length/(hi[2]-lo[2])
        off = ((lo[0]+hi[0])/2, lo[1], (lo[2]+hi[2])/2)
        M = lambda p: tuple((p[i]-off[i])*s for i in range(3))
        for part in self.parts.values():
            part["pivot"] = M(part["pivot"])
            part["faces"] = [([M(p) for p in pts], uv, g, c) for pts, uv, g, c in part["faces"]]

    def build_scene(self, tex_path):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.atlas_image(tex_path)
        img = bpy.data.images.load(tex_path)
        img.pack()
        def material(name, glow):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nt = m.node_tree
            bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = img
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.75
            if glow:
                nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 1.0
            return m
        mats = [material(f"MAT_{self.name}", False), material(f"MAT_{self.name}_Glow", True)]
        # Blender is Z-up; (x, y, z) -> (x, -z, y) exports back to Y-up / +Z forward
        B = lambda p: (p[0], -p[2], p[1])
        root = bpy.data.objects.new(self.name, None)
        bpy.context.collection.objects.link(root)
        objs = [root]
        for pname, part in self.parts.items():
            if not part["faces"]:
                continue
            piv = part["pivot"]
            verts, index, faces, uvs, mi = [], {}, [], [], []
            seen = set()
            for pts, uv, glow, _c in part["faces"]:
                ids = []
                for p in pts:
                    q = tuple(round(v, 5) for v in B(sub(p, piv)))
                    if q not in index:
                        index[q] = len(verts); verts.append(q)
                    ids.append(index[q])
                clean = [(i, t) for n, (i, t) in enumerate(zip(ids, uv)) if i not in ids[:n]]
                if len(clean) < 3 or frozenset(ids) in seen:
                    continue
                seen.add(frozenset(ids))
                faces.append([i for i, _ in clean]); uvs.append([t for _, t in clean]); mi.append(1 if glow else 0)
            me = bpy.data.meshes.new(pname)
            me.from_pydata(verts, [], faces)
            layer = me.uv_layers.new(name="UVMap")
            me.materials.append(mats[0]); me.materials.append(mats[1])
            for poly, uv, m in zip(me.polygons, uvs, mi):
                poly.material_index = m
                for k, li in enumerate(poly.loop_indices):
                    layer.data[li].uv = uv[k]
            me.update()
            ob = bpy.data.objects.new(f"{pname}", me)
            ob.location = B(piv)
            ob.parent = root
            bpy.context.collection.objects.link(ob)
            objs.append(ob)
        return objs

    def tris(self):
        return sum(len(f[0])-2 for p in self.parts.values() for f in p["faces"])

def export(model, folder, tex_dir):
    os.makedirs(folder, exist_ok=True); os.makedirs(tex_dir, exist_ok=True)
    tex = os.path.join(tex_dir, model.name + ".png")
    model.build_scene(tex)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, model.name+".glb"), export_format="GLB", export_yup=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(folder, model.name+".fbx"), path_mode="COPY",
                             embed_textures=True, bake_space_transform=True, add_leaf_bones=False,
                             object_types={"EMPTY", "MESH"})
