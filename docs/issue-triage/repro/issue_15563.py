# Issue 15563: moving a Link (to a group) into another document also moves the original group
import FreeCAD as App, Part, tempfile, os
tmp = tempfile.mkdtemp()
d1 = App.newDocument("A"); d1.saveAs(os.path.join(tmp, "a.FCStd"))
g = d1.addObject("App::DocumentObjectGroup", "Group")
sub = d1.addObject("App::DocumentObjectGroup", "Sub"); g.addObject(sub)
s1 = d1.addObject("Sketcher::SketchObject", "Sketch"); sub.addObject(s1)
s1.addGeometry(Part.LineSegment(App.Vector(0, 0, 0), App.Vector(5, 0, 0)))
lk = d1.addObject("App::Link", "Link"); lk.LinkedObject = g
d1.recompute()
d2 = App.newDocument("B"); d2.saveAs(os.path.join(tmp, "b.FCStd"))
before = sorted(o.Name for o in d1.Objects)
moved = d2.moveObject(lk, True)   # what drag & drop to another document does (recursive)
d1.recompute(); d2.recompute()
after1 = sorted(o.Name for o in d1.Objects); after2 = sorted(o.Name for o in d2.Objects)
print("doc A before", before, flush=True); print("doc A after ", after1, flush=True); print("doc B after ", after2, flush=True)
lost = [n for n in before if n not in after1 and n != "Link"]
gg = d1.getObject("Group")
print("group in A:", gg is not None, "children", [o.Name for o in gg.Group] if gg else None, flush=True)
if lost or (gg and len(gg.Group) == 0):
    print("REPRODUCED: moving the link also moved/dissolved the original group:", lost)
else:
    print("NOT_REPRODUCED")
