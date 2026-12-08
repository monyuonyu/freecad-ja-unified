# Issue 30860: STEP export of the reporter's Timer body comes out corrupted (faces missing when the STEP
# is opened again). Recompute the file, export the Body to STEP with Import.export, read it back with
# Part.read and compare validity, volume and the number of faces with the model.
import FreeCAD, os, tempfile, Part, Import
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30860", "Timer.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
body = doc.getObject("Body")
s = body.Shape
print("model: valid", s.isValid(), "volume", round(s.Volume, 4), "faces", len(s.Faces), "solids", len(s.Solids))
errs = [o.Name for o in doc.Objects if "Invalid" in o.State]
print("features in error:", errs)
out = os.path.join(tempfile.mkdtemp(), "timer.step")
Import.export([body], out)
r = Part.read(out)
print("STEP size", os.path.getsize(out))
print("read back: valid", r.isValid(), "volume", round(r.Volume, 4), "faces", len(r.Faces), "solids", len(r.Solids))
chk = ""
try:
    r.check(True)
except Exception as e:
    chk = str(e)[:400]
print("check:", chk or "ok")
bad = (not r.isValid()) or abs(r.Volume - s.Volume) > 1e-3 * abs(s.Volume) or len(r.Faces) != len(s.Faces)
print("REPRODUCED (STEP differs from the model)" if bad else "NOT_REPRODUCED")
