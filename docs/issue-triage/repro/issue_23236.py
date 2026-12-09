# Issue 23236: PartDesign Draft with a face that OCC cannot draft (box top face, parallel to the neutral plane).
# Checks: with Reversed=False the whole Draft fails (makeElementDraft gets retry=reversed, so the bad face is not
# skipped), while with Reversed=True it is skipped. Expected: both settings skip the face and draft the others.
import FreeCAD
doc = FreeCAD.newDocument("d")
body = doc.addObject("PartDesign::Body", "Body")
box = body.newObject("PartDesign::AdditiveBox", "Box")
box.Length = 20; box.Width = 20; box.Height = 10
doc.recompute()
xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
top = [f"Face{i+1}" for i, f in enumerate(box.Shape.Faces)
       if abs(f.normalAt(0, 0).z) > 0.99 and f.CenterOfMass.z > 5][0]
res = {}
for rev in (False, True):
    for faces in (["Face1", "Face2"], ["Face1", "Face2", top]):
        d = body.newObject("PartDesign::Draft", "Draft")
        d.Base = (box, faces); d.NeutralPlane = (xy, [""]); d.Angle = 5.0; d.Reversed = rev
        doc.recompute()
        ok = d.isValid()
        res[(rev, len(faces))] = (ok, d.Shape.Volume if ok else None, d.getStatusString())
        body.removeObject(d); doc.removeObject(d.Name); doc.recompute()
for k, v in res.items():
    print("Reversed=%s nfaces=%d valid=%s vol=%s status=%s" % (k[0], k[1], *v))
bad = [rev for rev in (False, True) if res[(rev, 2)][0] and not res[(rev, 3)][0]]
print("REPRODUCED (Draft fails instead of skipping the undraftable face when Reversed=%s)" % bad if bad
      else "NOT_REPRODUCED")
