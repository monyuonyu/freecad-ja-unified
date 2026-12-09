# Issue 34520: importing a .glb whose node matrix is a plain rotation stored as float32 (not exactly
# orthonormal in double) fails with "Moving with scaling transformation is forbidden" and adds nothing.
# Writes the reporter's 740-byte one-triangle file to a temp folder and imports it with Import.insert.
import FreeCAD as App, Import, json, struct, tempfile, os
matrix = [0.9992628693580627, 0.0, 0.03838908672332764, 0.0, 0.0, 1.0, 0.0, 0.0,
          -0.03838908672332764, 0.0, 0.9992628693580627, 0.0,
          4.797715663909912, 0.0, -0.4638264775276184, 1.0]
gltf = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "matrix": matrix}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "mode": 4}]}],
        "buffers": [{"byteLength": 48}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962},
                        {"buffer": 0, "byteOffset": 36, "byteLength": 12, "target": 34963}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [1, 1, 0]},
                      {"bufferView": 1, "componentType": 5125, "count": 3, "type": "SCALAR"}]}
js = json.dumps(gltf, separators=(",", ":")).encode()
js += b" " * ((4 - len(js) % 4) % 4)
bin_ = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0) + struct.pack("<3I", 0, 1, 2)
total = 12 + 8 + len(js) + 8 + len(bin_)
data = b"glTF" + struct.pack("<II", 2, total)
data += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bin_
path = os.path.join(tempfile.mkdtemp(), "gltf_float32_rotation.glb")
open(path, "wb").write(data)
doc = App.newDocument("G")
err = None
try:
    Import.insert(path, doc.Name)
except Exception as e:
    err = "%s: %s" % (type(e).__name__, e)
shapes = [o for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull()]
print("bytes", len(data), "error", err, "objects", [(o.Name, o.TypeId) for o in doc.Objects])
if err and "scaling" in err:
    print("REPRODUCED: glTF import failed:", err)
elif not shapes:
    print("REPRODUCED: glTF import created no shape", err)
else:
    print("NOT_REPRODUCED: imported", len(shapes), "shape(s), valid", [o.Shape.isValid() for o in shapes])
