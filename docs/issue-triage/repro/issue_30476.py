# Issue 30476: with the document unit system "US customary" (UnitSystem index 2), the preferred
# user unit for a length is "thou" instead of "in". Check getUserPreferred() for 1 mm and 25.4 mm.
import FreeCAD
doc = FreeCAD.newDocument("u")
names = doc.getEnumerationsOfProperty("UnitSystem")
print("unit systems:", names)
idx = [i for i, n in enumerate(names) if "US" in n or "ft-in" in n.lower() or "Customary" in n]
print("US-like indices:", idx)
doc.UnitSystem = 2
print("UnitSystem now:", doc.UnitSystem)
# In the GUI the active document's unit system becomes the active schema; in FreeCADCmd set it directly.
FreeCAD.Units.setSchema(2)
print("schema:", FreeCAD.Units.listSchemas(2))
q = FreeCAD.Units.Quantity(1, FreeCAD.Units.Length).getUserPreferred()
q2 = FreeCAD.Units.Quantity(25.4, FreeCAD.Units.Length).getUserPreferred()
print("1 mm ->", q)
print("25.4 mm ->", q2)
print("REPRODUCED (unit %s)" % q[2] if q[2] == "thou" else "NOT_REPRODUCED (unit %s)" % q[2])
