# Issue 20342: Groove of a sketch with a B-spline (point coincident on external geometry)
# fails at 360 degrees around Z; works below 360 or when the sketch is rotated slightly.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "20342", "FearsonBit_2.FCStd")
d = App.openDocument(F); d.recompute()
body = d.getObject("Body"); sk = d.getObject("Sketch001"); pad = d.getObject("Pad")
print("sketch geometry:", [type(g).__name__ for g in sk.Geometry], "external:", sk.ExternalGeometry)
g = body.newObject("PartDesign::Groove", "Groove")
g.Profile = sk; g.ReferenceAxis = (body.Origin.OriginFeatures[2], [""])  # Z axis of the Body
print("axis", body.Origin.OriginFeatures[2].Role if hasattr(body.Origin.OriginFeatures[2], "Role") else body.Origin.OriginFeatures[2].Name); g.Angle = 360
res = {}
for ang in (360, 359, 180):
    g.Angle = ang; d.recompute()
    ok = g.isValid() and len(g.Shape.Solids) == 1 and g.Shape.Volume < pad.Shape.Volume - 1e-6
    res[ang] = (ok, g.getStatusString(), round(g.Shape.Volume, 3) if not g.Shape.isNull() else None)
    print("angle", ang, res[ang])
print("pad volume", round(pad.Shape.Volume, 3))
if not res[360][0] and res[359][0]: print("REPRODUCED: 360 degree groove fails while 359 works:", res[360][1])
elif res[360][0]: print("NOT_REPRODUCED: 360 degree groove works")
else: print("NOT_REPRODUCED (unclear setup): groove fails at all angles:", res)
