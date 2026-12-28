"""Build every model: python3 build.py [output_dir] [name_filter]"""
import sys, os, json
from pbr import export
from characters import all_characters
from vehicles import all_vehicles
from world import all_environment, all_props, all_ui

out = sys.argv[1] if len(sys.argv) > 1 else "../pack"
flt = sys.argv[2] if len(sys.argv) > 2 else ""
groups = [("01_Characters", all_characters), ("02_Vehicles", all_vehicles), ("03_Environment", all_environment),
          ("04_Props", all_props), ("05_UI_FX", all_ui)]
stats = []
for folder, fn in groups:
    for m in fn():
        if flt and flt not in m.name:
            continue
        export(m, os.path.join(out, folder), os.path.join(out, "Textures"))
        lo, hi = m.bounds()
        stats.append({"folder": folder, "name": m.name, "tris": m.tris(),
                      "width": round(hi[0]-lo[0], 2), "height": round(hi[1]-lo[1], 2), "length": round(hi[2]-lo[2], 2),
                      "colors": m.colors[:6], "parts": [k for k, v in m.parts.items() if v["faces"]]})
        print("OK", m.name, m.tris(), flush=True)
if flt:
    old = json.load(open(os.path.join(out, "stats.json")))
    new = {s["name"]: s for s in stats}
    json.dump([new.get(s["name"], s) for s in old], open(os.path.join(out, "stats.json"), "w"), indent=1)
else:
    json.dump(stats, open(os.path.join(out, "stats.json"), "w"), indent=1)
