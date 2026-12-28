"""PBR export: smart UV unwrap, procedural BaseColor / Normal / ORM maps, baked AO, smooth shading, door animation."""
import os, math, colorsys
import numpy as np
import bpy
from PIL import Image
from scipy import ndimage
import lib
from lib import sub

SKINS = {"#d89a6c", "#bd7c4f", "#9b603c"}
GLASSES = {"#1d3550", "#5f8fb8", "#4e7fa8", "#4f8fc4", "#33485c", "#5d6670", "#3f8fc4"}
CONCRETE = {"#b9bcb8", "#c4c6c2", "#d6d8d4", "#c9cbc6", "#8d8f8b", "#e9e8e2", "#e4e1d8"}
STONE = {"#c99560", "#8f6238", "#e3bd8a", "#b0583a", "#e7b3a8", "#b9776d", "#c99a78", "#c07a55", "#8f5236", "#d9b183",
         "#a97c50", "#efe0c8", "#a8574a"}
METAL = {"#aeb4bd", "#c3c7cd", "#6e747c", "#8d9298", "#c9ccd1", "#e7b32b", "#d9a521"}
FLAT = {"#3e8e3a", "#5aab3f", "#2f7a35"}
# class -> (roughness, metallic, colour variation, height strength)
PROPS = {"paint": (.28, .10, .022, .04), "fabric": (.88, 0, .10, .55), "skin": (.58, 0, .07, .12),
         "hair": (.45, 0, .22, .7), "leather": (.42, 0, .08, .25), "glass": (.07, .55, .06, 0),
         "rubber": (.92, 0, .10, .6), "metal": (.34, .9, .08, .15), "stone": (.82, 0, .14, 1.0),
         "plaster": (.85, 0, .09, .45), "concrete": (.88, 0, .13, .7), "asphalt": (.92, 0, .24, 1.0),
         "wood": (.62, 0, .18, .6), "plastic": (.45, 0, .05, .08)}

def rgb(c): return tuple(int(c[i:i+2], 16)/255 for i in (1, 3, 5))

def classify(c, name):
    r, g, b = rgb(c); h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if c in SKINS: return "skin"
    if c in METAL: return "metal"
    if name.startswith("CHR"):
        if "Cow" in name: return "hair"
        if v < .16: return "leather"
        if 10 < h < 40 and s > .45 and v < .35: return "hair"
        return "fabric"
    if c in GLASSES: return "glass"
    if name.startswith("VEH"):
        if c in ("#1d1e22", "#15161a"): return "rubber"
        return "paint"
    if c == "#4a4b50": return "asphalt"
    if c in STONE: return "stone"
    if c in CONCRETE: return "concrete"
    if 15 < h < 40 and s > .45 and .2 < v < .75: return "wood"
    if name.startswith("PRP"): return "plastic" if s > .4 else "paint"
    if v < .25: return "paint"
    return "plaster"

def _hash(ix, iy, iz):
    n = (ix*374761393 + iy*668265263 + iz*2147483647) & 0xffffffff
    n = ((n ^ (n >> 13))*1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff).astype(np.float32)/65535

def noise(p, scale):
    q = p*scale
    i = np.floor(q).astype(np.int64); f = (q-i).astype(np.float32); f = f*f*(3-2*f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1-f[:, 0])*(f[:, 1] if dy else 1-f[:, 1])*(f[:, 2] if dz else 1-f[:, 2])
                out = out + w*_hash(i[:, 0]+dx, i[:, 1]+dy, i[:, 2]+dz)
    return out

def surface_detail(cls, p, n):
    """Return (tint multiplier, height 0..1, roughness offset) for pixels of one material class."""
    N = len(p)
    lo = noise(p, 1.6); mid = noise(p, 9.0); hi = noise(p, 55.0)
    var = PROPS[cls][2]
    tint = 1 + var*((lo-.5)*1.0 + (mid-.5)*0.7 + (hi-.5)*0.6)*1.6
    height = 0.5 + (mid-.5)*0.4 + (hi-.5)*0.4
    rough = (mid-.5)*0.12
    horiz = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), p[:, 2], p[:, 0])
    if cls == "stone":
        bh, bw = 0.34, 0.72
        row = np.floor(p[:, 1]/bh)
        u = horiz/bw + 0.5*np.mod(row, 2)
        d = np.minimum(np.abs(p[:, 1]/bh-np.round(p[:, 1]/bh))*bh, np.abs(u-np.round(u))*bw)
        wall = np.abs(n[:, 1]) < .6
        mortar = (d < 0.014) & wall
        block = _hash(np.floor(u).astype(np.int64), row.astype(np.int64), np.zeros(N, np.int64))
        tint = tint*np.where(wall, 0.90+0.18*block, 1.0)
        tint = np.where(mortar, tint*0.72, tint)
        height = np.where(mortar, 0.05, height)
    elif cls in ("plaster", "concrete"):
        streak = noise(np.stack([horiz*7, p[:, 1]*0.5, horiz*0], 1), 1.0)
        tint = tint*(1-0.16*np.clip((streak-.55)*3, 0, 1))
    elif cls == "asphalt":
        speck = noise(p, 120.0)
        crack = np.abs(noise(p, 1.1)-.5) < .006
        tint = tint*(0.85+0.3*speck)
        tint = np.where(crack, tint*0.55, tint); height = np.where(crack, 0.0, height+(speck-.5)*0.5)
    elif cls == "wood":
        g = np.sin((p[:, 1]*42 + noise(p, 4.0)*9 + horiz*3))
        tint = tint*(1+0.11*g); height = height+0.15*g
    elif cls == "fabric":
        weave = np.sin(p[:, 1]*520)*np.sin(horiz*520)
        fold = noise(p*np.array([1.0, 0.35, 1.0]), 13.0)
        tint = tint*(1+0.035*weave)*(1+0.16*(fold-.5))
        height = 0.5+(fold-.5)*0.9+0.12*weave
    elif cls == "hair":
        strand = noise(p*np.array([1.0, 0.12, 1.0]), 160.0)
        tint = tint*(0.8+0.45*strand); height = strand
    elif cls == "metal":
        brush = noise(p*np.array([1.0, 12.0, 1.0]), 10.0)
        rough = rough+(brush-.5)*0.18
    elif cls == "glass":
        sky = np.clip(np.sin((p[:, 1]*3.2+horiz*1.7))*0.5+0.5, 0, 1)
        tint = tint*(0.85+0.4*sky**3); height = height*0+0.5
    elif cls == "paint":
        height = height*0+0.5+(hi-.5)*0.2
    return tint, height, rough

def raster(tris, S):
    """tris: list of (uv 3x2, pos 3x3, normal, colour index). Returns mask, pos, normal, cid."""
    mask = np.zeros((S, S), bool); P = np.zeros((S, S, 3), np.float32)
    Nn = np.zeros((S, S, 3), np.float32); C = np.zeros((S, S), np.int16)
    px = [np.stack([t[0][:, 0]*S-.5, (1-t[0][:, 1])*S-.5], 1) for t in tris]
    for (uv, pos, nor, ci), q in zip(tris, px):          # seed tiny islands
        for w in ((1,0,0),(0,1,0),(0,0,1),(.34,.33,.33),(.5,.5,0),(0,.5,.5),(.5,0,.5)):
            x, y = np.clip(np.round(np.dot(w, q)).astype(int), 0, S-1)
            mask[y, x] = True; P[y, x] = np.dot(w, pos); Nn[y, x] = nor; C[y, x] = ci
    for (uv, pos, nor, ci), q in zip(tris, px):
        x0, y0 = np.clip(np.floor(q.min(0)).astype(int), 0, S-1)
        x1, y1 = np.clip(np.ceil(q.max(0)).astype(int), 0, S-1)
        (ax, ay), (bx, by), (cx, cy) = q
        den = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1))
        a = ((by-cy)*(gx-cx)+(cx-bx)*(gy-cy))/den
        b = ((cy-ay)*(gx-cx)+(ax-cx)*(gy-cy))/den
        c = 1-a-b
        ins = (a >= -.02) & (b >= -.02) & (c >= -.02)
        if not ins.any():
            continue
        X, Y = gx[ins], gy[ins]
        mask[Y, X] = True
        P[Y, X] = a[ins][:, None]*pos[0]+b[ins][:, None]*pos[1]+c[ins][:, None]*pos[2]
        Nn[Y, X] = nor; C[Y, X] = ci
    return mask, P, Nn, C

def sizes(name):
    big = name.startswith(("VEH", "CHR", "ENV_Landmark", "ENV_KGMU", "ENV_Building", "ENV_Road", "ENV_Flyover", "ENV_Hospital"))
    return (1024, 512) if big else (512, 256)

def bake_maps(name, tris, colours, ao, out):
    S, S2 = sizes(name)
    mask, P, Nn, C = raster(tris, S)
    base = np.zeros((S, S, 3), np.float32); height = np.full((S, S), .5, np.float32)
    rough = np.ones((S, S), np.float32)*.8; metal = np.zeros((S, S), np.float32); hs = np.zeros((S, S), np.float32)
    classes = [classify(c, name) for c in colours]
    cm = C[mask]; p = P[mask].astype(np.float64); n = Nn[mask]
    b_ = np.zeros((len(cm), 3), np.float32); h_ = np.zeros(len(cm), np.float32)
    r_ = np.zeros(len(cm), np.float32); m_ = np.zeros(len(cm), np.float32); s_ = np.zeros(len(cm), np.float32)
    colrgb = np.array([rgb(c) for c in colours], np.float32)
    for cls in set(classes):
        sel = np.isin(cm, [i for i, k in enumerate(classes) if k == cls])
        if not sel.any():
            continue
        tint, h, dr = surface_detail(cls, p[sel], n[sel])
        R, M, _, H = PROPS[cls]
        col = colrgb[cm[sel]]*np.asarray(tint, np.float32)[:, None]
        # road dust and wear near the ground
        if name.startswith(("VEH", "ENV", "PRP")) and cls not in ("glass", "asphalt"):
            lim = 0.55 if name.startswith("VEH") else 0.7
            d = np.clip(1-p[sel][:, 1]/lim, 0, 1)*noise(p[sel], 7.0)
            col = col*(1-d[:, None]*0.55) + np.array([.42, .34, .24], np.float32)*(d[:, None]*0.55)
            dr = dr+d*0.35
        b_[sel] = col; h_[sel] = h; r_[sel] = np.clip(R+dr, .04, 1); m_[sel] = M; s_[sel] = H
    base[mask] = b_; height[mask] = h_; rough[mask] = r_; metal[mask] = m_; hs[mask] = s_
    idx = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    base, height, rough, metal, hs = [a[idx[0], idx[1]] for a in (base, height, rough, metal, hs)]
    aoi = np.asarray(Image.fromarray((np.clip(ao, 0, 1)*255).astype(np.uint8)).resize((S, S), Image.BILINEAR), np.float32)/255
    aoi = ndimage.uniform_filter(aoi[idx[0], idx[1]], S//170)
    base = np.clip(base*(0.42+0.58*aoi)[..., None], 0, 1)
    du = np.gradient(height, axis=1); dv = -np.gradient(height, axis=0)
    du = np.where(np.abs(du) > .45, 0, du); dv = np.where(np.abs(dv) > .45, 0, dv)
    nx, ny = -du*hs*1.6, -dv*hs*1.6
    l = np.sqrt(nx*nx+ny*ny+1)
    nm = np.stack([nx/l, ny/l, 1/l], 2)*0.5+0.5
    u8 = lambda a: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8))
    paths = [os.path.join(out, f"{name}_{k}.jpg") for k in ("BaseColor", "Normal", "ORM")]
    u8(base).save(paths[0], quality=84)
    u8(nm).resize((S2, S2), Image.LANCZOS).save(paths[1], quality=84)
    u8(np.stack([aoi, rough, metal], 2)).resize((S2, S2), Image.LANCZOS).save(paths[2], quality=82)
    return paths

def export(model, folder, tex_dir):
    name = model.name
    if name.startswith(("UI3D", "FX")):
        return lib.export(model, folder, tex_dir)
    os.makedirs(folder, exist_ok=True); os.makedirs(tex_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    atlas = os.path.join(tex_dir, name+"_Decal.png")
    model.atlas_image(atlas)
    atlas_img = bpy.data.images.load(atlas)

    B = lambda p: (p[0], -p[2], p[1])
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    surf = bpy.data.materials.new(f"MAT_{name}")
    decal = bpy.data.materials.new(f"MAT_{name}_Decal")
    glowm = bpy.data.materials.new(f"MAT_{name}_Glow")
    objs, meta = [], []
    for pname, part in model.parts.items():
        if not part["faces"]:
            continue
        piv = part["pivot"]; verts, index, faces, uvs, mi, cols, seen = [], {}, [], [], [], [], set()
        for pts, uv, glow, col in part["faces"]:
            ids = []
            for p in pts:
                q = tuple(round(v, 5) for v in B(sub(p, piv)))
                if q not in index:
                    index[q] = len(verts); verts.append(q)
                ids.append(index[q])
            clean = [(i, t) for k, (i, t) in enumerate(zip(ids, uv)) if i not in ids[:k]]
            if len(clean) < 3 or frozenset(ids) in seen:
                continue
            seen.add(frozenset(ids))
            faces.append([i for i, _ in clean]); uvs.append([t for _, t in clean])
            mi.append(2 if glow else (1 if col is None or col in FLAT else 0)); cols.append(col)
        me = bpy.data.meshes.new(pname)
        me.from_pydata(verts, [], faces)
        layer = me.uv_layers.new(name="UVMap")
        for m in (surf, decal, glowm):
            me.materials.append(m)
        for poly, uv, m in zip(me.polygons, uvs, mi):
            poly.material_index = m; poly.select = (m == 0); poly.use_smooth = True
            for k, li in enumerate(poly.loop_indices):
                layer.data[li].uv = uv[k]
        me.set_sharp_from_angle(angle=math.radians(48))
        for e in me.edges: e.select = False
        for v in me.vertices: v.select = False
        ob = bpy.data.objects.new(pname, me); ob.location = B(piv); ob.parent = root
        sc.collection.objects.link(ob); objs.append(ob); meta.append((cols, piv))

    # unwrap the surface faces of every part into one shared 0-1 space
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in objs:
        for poly in ob.data.polygons:
            poly.select = poly.material_index == 0
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    # ambient occlusion bake
    lo, hi = model.bounds()
    size = max(hi[i]-lo[i] for i in range(3))
    w = bpy.data.worlds.new("w"); sc.world = w
    w.light_settings.distance = min(max(size*0.14, 0.12), 1.6)
    ao_img = bpy.data.images.new("ao", 512, 512, float_buffer=True)
    ao_img.generated_color = (1, 1, 1, 1)
    dummy = bpy.data.images.new("dummy", 8, 8)
    for m, img in ((surf, ao_img), (decal, dummy), (glowm, dummy)):
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
        m.node_tree.nodes.active = t; t.select = True
    gm = bpy.data.meshes.new("g"); g = size*2
    gm.from_pydata([(-g, -g, -0.001), (g, -g, -0.001), (g, g, -0.001), (-g, g, -0.001)], [], [(0, 1, 2, 3)])
    ground = bpy.data.objects.new("g", gm); sc.collection.objects.link(ground)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 32
    for ob in objs:
        ob.select_set(True)
    bpy.ops.object.bake(type="AO", margin=2, use_clear=False)
    buf = np.empty(512*512*4, np.float32); ao_img.pixels.foreach_get(buf)
    ao = buf.reshape(512, 512, 4)[::-1, :, 0]
    bpy.data.objects.remove(ground)

    # gather triangles
    colours, tris = [], []
    for ob, (cols, piv) in zip(objs, meta):
        me = ob.data; me.calc_loop_triangles()
        uvd = me.uv_layers.active.data
        off = np.array(ob.location)
        for lt in me.loop_triangles:
            poly = me.polygons[lt.polygon_index]
            if poly.material_index != 0:
                continue
            c = cols[lt.polygon_index]
            if c not in colours:
                colours.append(c)
            uv = np.array([uvd[l].uv[:] for l in lt.loops], np.float64)
            pos = np.array([me.vertices[v].co[:] for v in lt.vertices])+off
            pos = np.stack([pos[:, 0], pos[:, 2], -pos[:, 1]], 1)
            nb = poly.normal
            tris.append((uv, pos, (nb[0], nb[2], -nb[1]), colours.index(c)))
    paths = bake_maps(name, tris, colours, ao, tex_dir)

    # final materials
    def setup(m, base, normal=None, orm=None, emit=False, rough=0.5):
        m.node_tree.nodes.clear()
        nt = m.node_tree
        outn = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs[0], outn.inputs[0])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = base
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.0
        if normal:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = normal
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
        if orm:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = orm
            sp = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(t.outputs["Color"], sp.inputs[0])
            nt.links.new(sp.outputs["Green"], bsdf.inputs["Roughness"])
            nt.links.new(sp.outputs["Blue"], bsdf.inputs["Metallic"])
    bi, ni, oi = [bpy.data.images.load(p) for p in paths]
    ni.colorspace_settings.name = "Non-Color"; oi.colorspace_settings.name = "Non-Color"
    setup(surf, bi, ni, oi)
    setup(decal, atlas_img, rough=0.35)
    setup(glowm, atlas_img, emit=True)
    for img in (atlas_img, bi, ni, oi):
        img.pack()

    for ob in objs:
        used = sorted({p.material_index for p in ob.data.polygons})
        mats = [ob.data.materials[i] for i in used]
        new = [used.index(p.material_index) for p in ob.data.polygons]
        ob.data.materials.clear()
        for m in mats:
            ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index", new)
        mod = ob.modifiers.new("wn", "WEIGHTED_NORMAL"); mod.keep_sharp = True; mod.weight = 60

    anim = False
    for ob in objs:
        if ob.name == "Door_Side":
            anim = True
            sc.frame_start, sc.frame_end = 0, 24
            start = ob.location.copy()
            for f, off in ((0, (0, 0, 0)), (8, (-0.09, 0, -0.06)), (24, (-0.09, 0, -0.92))):
                ob.location = [start[i]+B(off)[i] for i in range(3)]
                ob.keyframe_insert("location", frame=f)
            ob.animation_data.action.name = "DoorOpen"
            sc.frame_set(0)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, name+".glb"), export_format="GLB", export_yup=True,
                              export_apply=True, export_animations=anim, export_image_format="AUTO")
    bpy.ops.export_scene.fbx(filepath=os.path.join(folder, name+".fbx"), path_mode="COPY", embed_textures=True,
                             bake_space_transform=not anim, add_leaf_bones=False, bake_anim=anim,
                             object_types={"EMPTY", "MESH"})
