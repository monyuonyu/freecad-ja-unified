# Issue 32184: opening a VRML (.wrl) file and exporting the object to STEP writes no file.
# A .wrl opened in FreeCAD becomes an App::VRMLObject (display-only, no Part shape). Writes a small
# VRML box, makes the same object as File > Open does, exports it with Import.export and checks
# whether a STEP file was written and whether the user was told anything.
import os, tempfile
import FreeCAD as App, Import

tmp = tempfile.mkdtemp()
wrl = os.path.join(tmp, "box.wrl")
with open(wrl, "w") as f:
    f.write("#VRML V2.0 utf8\nShape { geometry Box { size 2 2 2 } }\n")
doc = App.newDocument("t32184")
obj = doc.addObject("App::VRMLObject", "box")
obj.VrmlFile = wrl
doc.recompute()
print("object", obj.TypeId, "has Shape:", hasattr(obj, "Shape"))
out = os.path.join(tmp, "out.step")
err = None
try:
    Import.export([obj], out)
except Exception as ex:
    err = str(ex)
exists = os.path.exists(out)
size = os.path.getsize(out) if exists else 0
print("export raised:", err, "file exists:", exists, "size:", size)
if not exists and err is None:
    print("REPRODUCED no STEP file is written and no error is raised")
elif exists:
    print("NOT_REPRODUCED a STEP file is written (%d bytes)" % size)
else:
    print("NOT_REPRODUCED the export reports an error:", err)
