# Issue 26639: STEP export of body "Inner Face" re-imports as broken geometry.
import FreeCAD as App, Part, Import, os, tempfile, sys
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26639/main-frame-share-copy.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
body = doc.Body001
sh = body.Shape
print("body state", body.State, "valid", sh.isValid(), "solids", len(sh.Solids), "vol %.3f" % sh.Volume, "faces", len(sh.Faces))
out = os.path.join(tempfile.mkdtemp(), "inner.step")
Import.export([body], out)
re = Part.read(out)
print("reimported valid", re.isValid(), "solids", len(re.Solids), "vol %.3f" % re.Volume, "faces", len(re.Faces))
# also the STEP the reporter attached
old = Part.read(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26639/main-frame-Inner Face.step")
print("reporter's step: valid", old.isValid(), "vol %.3f" % old.Volume, "faces", len(old.Faces))
bad = (not re.isValid()) or abs(re.Volume - sh.Volume) > 1e-3 * abs(sh.Volume) or re.Volume < 0
if bad:
    print("REPRODUCED: re-imported STEP differs/invalid")
else:
    print("NOT_REPRODUCED: re-imported STEP is valid and has the same volume")
