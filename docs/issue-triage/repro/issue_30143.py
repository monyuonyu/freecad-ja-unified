# Issue 30143: Part Slice Apart of "Cut_Cavity_From_Main_Body" by DatumPlane yields only one child (pieces nested in a compound).
import os
import FreeCAD as App, Part
import BOPTools.SplitFeatures as SF
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/30143/x/ballchain-clamp_JDMils.FCStd")
base = d.getObject("Cut002"); pl = d.getObject("DatumPlane")
d.recompute()
s = SF.makeSlice("Slice"); s.Base = base; s.Tools = [pl]; s.Mode = "Split"
d.recompute()
print("Slice: solids=%d top children=%s" % (len(s.Shape.Solids), [(c.ShapeType, len(c.Solids)) for c in s.Shape.childShapes()]))
# Slice Apart = Slice + CompoundFilter/explode per child
import CompoundTools.Explode as EX
kids = EX.explodeCompound(s)[1]
d.recompute()
print("exploded children:", len(kids), [(k.Name, len(k.Shape.Solids)) for k in kids])
if len(kids) < 2:
    print("REPRODUCED: Slice Apart gives %d piece object(s), the 2 solids are nested in one compound" % len(kids))
else:
    print("NOT_REPRODUCED")
