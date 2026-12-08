# Issue 31307: Part::Loft with Solid=True from open sections makes an invalid "solid" without any error.
# Loft two open arcs/polylines with Solid=True and check the feature's state and the shape's validity.
import FreeCAD as App, Part
V = App.Vector
doc = App.newDocument("l31307")
w1 = doc.addObject("Part::Feature", "W1"); w1.Shape = Part.Wire(Part.makePolygon([V(0,0,0), V(10,0,0), V(10,10,0)]))
w2 = doc.addObject("Part::Feature", "W2"); w2.Shape = Part.Wire(Part.makePolygon([V(0,0,10), V(12,0,10), V(12,12,10)]))
lo = doc.addObject("Part::Loft", "Loft")
lo.Sections = [w1, w2]; lo.Solid = True; lo.Ruled = False
doc.recompute()
st = lo.State
sh = lo.Shape
print("state", st, "null", sh.isNull(), "type", None if sh.isNull() else sh.ShapeType,
      "solids", 0 if sh.isNull() else len(sh.Solids), "valid", None if sh.isNull() else sh.isValid())
if "Invalid" in st or "Error" in st:
    print("NOT_REPRODUCED: the loft reports an error for open sections with Solid=True")
elif not sh.isNull() and len(sh.Solids) and not sh.isValid():
    print("REPRODUCED: an invalid solid is made without an error")
else:
    print("NOT_REPRODUCED: no invalid solid (shape type %s)" % (None if sh.isNull() else sh.ShapeType))
