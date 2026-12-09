# Issue 17046: the C++ DXF importer ignores the extrusion direction (gc 210) of 2D polylines, so
# LWPOLYLINEs with normal (0,0,-1) come in mirrored. Compare imported vertex positions with the OCS->WCS
# expectation (normal -Z: X_wcs = -X_ocs).
import os
import FreeCAD as App, Part, Import
P = os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/17046/Seite.dxf"
lines = [l.strip() for l in open(P, errors="replace").read().splitlines()]
pairs = list(zip(lines[0::2], lines[1::2]))
ents, cur = [], None
for code, val in pairs:
    if code == "0":
        if cur: ents.append(cur)
        cur = {"type": val, "pts": [], "n": (0, 0, 1)} if val == "LWPOLYLINE" else None
    elif cur is not None:
        if code == "10": cur["pts"].append([float(val), None])
        elif code == "20": cur["pts"][-1][1] = float(val)
        elif code == "230": cur["n"] = (0, 0, float(val))
if cur: ents.append(cur)
neg = [e for e in ents if e["n"][2] < 0]
print("LWPOLYLINE total", len(ents), "with normal -Z", len(neg))
p = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft"); p.SetBool("dxfUseLegacyImporter", False)
doc = App.newDocument("d"); Import.readDXF(P, doc.Name)
doc.recompute()
verts = []
for o in doc.Objects:
    if hasattr(o, "Shape") and not o.Shape.isNull():
        verts += [(round(v.Point.x, 3), round(v.Point.y, 3)) for v in o.Shape.Vertexes]
vs = set(verts)
print("imported objects", len(doc.Objects), "vertices", len(vs))
hit_raw = hit_wcs = 0
for e in neg:
    x, y = e["pts"][0]
    if (round(x, 3), round(y, 3)) in vs: hit_raw += 1
    if (round(-x, 3), round(y, 3)) in vs: hit_wcs += 1
print("-Z polylines whose first vertex is at OCS coords (mirrored):", hit_raw, " at correct WCS (-x,y):", hit_wcs)
if hit_raw > hit_wcs: print("REPRODUCED: -Z normal polylines imported mirrored (OCS not applied)")
else: print("NOT_REPRODUCED")
