# Issue 25475: in the reporter's light-mount-clamp-shim.FCStd (body "mount"), the chamfer at the far end
# fails with "BRep_API: command not done" at size 4 mm (4.4, 4.6) after an unrelated thickness change;
# upstream (2026-03) says the file now fails on open in 1.1 and dev as well (regression).
# Check: recompute everything, list every feature that is invalid, then try Chamfer005 at 4.0/4.2/4.3/4.4.
import os, sys, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/25475/light-mount-clamp-shim.FCStd")
for o in doc.Objects:
    o.touch()
doc.recompute()
bad = [(o.Name, o.Label) for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("invalid after full recompute:", bad)
import Part
for n in ("DatumLine", "DatumPlane002"):
    o = doc.getObject(n)
    ts = Part.getShape(o)
    print(n, o.TypeId, "state", o.State, "Shape.isNull", o.Shape.isNull(), "getShape.isNull", ts.isNull(), "MapMode", o.MapMode, "support", o.AttachmentSupport)
dp = doc.getObject("DatumPoint")
print("DatumPoint MapMode", dp.MapMode, "support", dp.AttachmentSupport)
deps = [o.Name for o in doc.getObject("Chamfer005").OutListRecursive if o.Name == "DatumPoint"]
print("Chamfer005 depends on DatumPoint:", bool(deps))
c = doc.getObject("Chamfer005")
print("Chamfer005 label", c.Label, "body", c.getParentGeoFeatureGroup().Label, "size", c.Size, "edges", c.Base[1] if c.Base else None)
fails = []
for s in (4.0, 4.2, 4.3, 4.4):
    c.Size = s
    doc.recompute()
    sh = c.Shape
    ok = c.isValid() and not sh.isNull() and sh.isValid()
    print("size %.1f state=%s valid=%s vol=%s" % (s, c.State, (not sh.isNull()) and sh.isValid(), None if sh.isNull() else round(sh.Volume, 3)))
    sys.stdout.flush()
    if not ok:
        fails.append(s)
if bad or fails:
    print("REPRODUCED: invalid features %s, Chamfer005 fails at %s" % (bad, fails))
else:
    print("NOT_REPRODUCED: everything recomputes and Chamfer005 works at 4.0-4.4")
