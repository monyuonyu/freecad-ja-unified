# Issue 33092: PartDesign Chamfer on the bottom face (Face4) with "Use All Edges" fails with
# "BRep_API: command not done", while the same face without UseAllEdges chamfers fine.
# The body is a Thickness with 1 mm walls, so a 1 mm chamfer on every edge eats whole walls;
# also try smaller sizes to tell an impossible size from a real failure.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33092", "Unnamed.FCStd"))
doc.recompute()
body = doc.getObject("Body")
tip = body.Tip
print("tip", tip.Name, "valid", tip.Shape.isValid(), "edges", len(tip.Shape.Edges))
res = {}
for allEdges, size in ((False, 1.0), (True, 1.0), (True, 0.4), (True, 0.2)):
    ch = body.newObject("PartDesign::Chamfer", "Chamfer")
    ch.Base = (tip, ["Face4"])
    ch.Size = size
    ch.UseAllEdges = allEdges
    doc.recompute()
    ok = "Invalid" not in ch.State and ch.Shape.isValid() and not ch.Shape.isNull()
    print("UseAllEdges", allEdges, "size", size, "state", ch.State, "valid", ok,
          "vol", round(ch.Shape.Volume, 3) if ok else None, "tipvol", round(tip.Shape.Volume, 3))
    res[(allEdges, size)] = ok
    body.removeObject(ch); doc.removeObject(ch.Name); body.Tip = tip
small = res[(True, 0.4)] or res[(True, 0.2)]
if res[(False, 1.0)] and not res[(True, 1.0)] and not small:
    print("REPRODUCED (UseAllEdges fails even with sizes well below the 1 mm wall)")
elif res[(False, 1.0)] and not res[(True, 1.0)]:
    print("NOT_REPRODUCED (UseAllEdges fails only at 1 mm = the wall thickness; smaller sizes work)")
else:
    print("NOT_REPRODUCED")
