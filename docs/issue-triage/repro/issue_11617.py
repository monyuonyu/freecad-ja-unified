# Issue 11617: Part Offset of a sphere whose Placement is moved fails with
# "BRepOffsetAPI_MakeOffsetShape not done" (works at the origin)
import FreeCAD, Part
doc = FreeCAD.newDocument("o")
res = {}
for name, pos in (("origin", FreeCAD.Vector(0, 0, 0)), ("moved", FreeCAD.Vector(5, 5, 0))):
    s = doc.addObject("Part::Sphere", "S_" + name)
    s.Placement.Base = pos
    o = doc.addObject("Part::Offset", "O_" + name)
    o.Source = s
    o.Value = 1.0
    doc.recompute()
    ok = o.isValid() and not o.Shape.isNull()
    st = o.getStatusString()
    vol = o.Shape.Volume if ok else None
    print(name, "valid", ok, st, vol)
    res[name] = ok
# also direct API
sh = Part.makeSphere(10)
sh.translate(FreeCAD.Vector(5, 5, 0))
try:
    print("makeOffsetShape direct volume", sh.makeOffsetShape(1.0, 1e-7).Volume)
except Exception as e:
    print("makeOffsetShape direct failed:", e)
print("REPRODUCED (offset of moved sphere fails)" if res["origin"] and not res["moved"] else "NOT_REPRODUCED %r" % res)
