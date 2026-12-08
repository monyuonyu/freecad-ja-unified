# Issue 16432: mergeProject of a PartDesign file prints "Missing element name prefix id" / "Invalid element name string id"
import FreeCAD as App, Part, Sketcher, os, tempfile, sys
tmp = tempfile.mkdtemp()
src = os.path.join(tmp, "part.FCStd")
d = App.newDocument("Src")
b = d.addObject("PartDesign::Body", "Body")
sk = b.newObject("Sketcher::SketchObject", "Sketch")
pts = [App.Vector(0,0,0), App.Vector(10,0,0), App.Vector(10,5,0), App.Vector(0,5,0)]
for i in range(4): sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1)%4]))
pad = b.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 3
d.recompute(); d.saveAs(src); App.closeDocument("Src")
# capture console output
msgs = []
class Obs:
    def __init__(self): pass
    def warning(self, s): msgs.append(s)
    def error(self, s): msgs.append(s)
    def log(self, s): msgs.append(s)
    def message(self, s): msgs.append(s)
    def critical(self, s): msgs.append(s)
o = Obs(); App.Console.AddObserver(o) if hasattr(App.Console, "AddObserver") else None
t = App.newDocument("Target")
b2 = t.addObject("PartDesign::Body", "B0"); sk2 = b2.newObject("Sketcher::SketchObject", "S0")
for i in range(4): sk2.addGeometry(Part.LineSegment(pts[i]*2, pts[(i+1)%4]*2))
p2 = b2.newObject("PartDesign::Pad", "P0"); p2.Profile = sk2; t.recompute()
t.mergeProject(src)
t.mergeProject(src)
print("merged pads:", [(x.Name, x.isValid(), x.Shape.ElementMapSize) for x in t.Objects if x.TypeId == "PartDesign::Pad"], flush=True)
t.recompute()
App.Console.RemoveObserver(o) if hasattr(App.Console, "RemoveObserver") else None
bad = [m for m in msgs if "element name" in m]
print("objects:", [x.Name for x in t.Objects][:8], flush=True)
print("messages:", [m.strip() for m in msgs][:10], flush=True)
print(("REPRODUCED: " + bad[0].strip()) if bad else "NOT_REPRODUCED (no element-name message captured; check raw output above)")
