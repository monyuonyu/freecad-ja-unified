# Issue 24930: uniform node scale in glTF read wrong (reported as scale 1, OCCT RWGltf).
# Build a tiny glTF: one triangle (0,0,0),(1,0,0),(0,1,0); node A uniform scale 3,
# node B non-uniform scale (3,3,3.0001) for comparison.
import json, base64, struct, os, FreeCAD as App
d = os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/tmp/gltf"
pos = struct.pack("<9f", 0,0,0, 1,0,0, 0,1,0)
idx = struct.pack("<3H", 0, 1, 2) + b"\0\0"
buf = pos + idx
def gl(scale):
    return {
     "asset": {"version": "2.0"},
     "buffers": [{"byteLength": len(buf), "uri": "data:application/octet-stream;base64," + base64.b64encode(buf).decode()}],
     "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962},
                     {"buffer": 0, "byteOffset": 36, "byteLength": 6, "target": 34963}],
     "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0,0,0], "max": [1,1,0]},
                   {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"}],
     "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
     "nodes": [{"mesh": 0, "scale": scale}],
     "scenes": [{"nodes": [0]}], "scene": 0}
import Import
res = {}
for name, sc in (("uniform", [3, 3, 3]), ("nonuniform", [3, 3, 3.0001])):
    fn = os.path.join(d, name + ".gltf")
    json.dump(gl(sc), open(fn, "w"))
    doc = App.newDocument(name)
    Import.insert(fn, doc.Name)
    doc.recompute()
    bbs = [o.Shape.BoundBox for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Faces]
    xmax = max(b.XMax for b in bbs) if bbs else None
    # units: glTF is metres, FreeCAD mm -> expect 3000
    res[name] = xmax
    print(name, "scale", sc, "-> XMax", xmax)
if res["uniform"] is not None and abs(res["uniform"] - res["nonuniform"]) > 1:
    print("REPRODUCED: uniform scale read differently from (almost the same) non-uniform scale")
else:
    print("NOT_REPRODUCED: uniform scale applied like the non-uniform one")
