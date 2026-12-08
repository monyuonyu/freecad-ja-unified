# Issue 15663: addExternal() from an App::Link to a sketch (same or other document) fails
import FreeCAD as App, Part
d1 = App.newDocument("Src")
s = d1.addObject("Sketcher::SketchObject", "Sketch")
pts = [App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(10, 5, 0), App.Vector(0, 5, 0)]
for i in range(4): s.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
d1.recompute(); import tempfile, os; d1.saveAs(os.path.join(tempfile.mkdtemp(), "src.FCStd"))
res = {}
for name, doc in (("same-doc", d1), ("cross-doc", (lambda dd: (dd.saveAs(os.path.join(tempfile.mkdtemp(), "dst.FCStd")), dd)[1])(App.newDocument("Dst")))):
    lk = doc.addObject("App::Link", "Link"); lk.LinkedObject = s; lk.Placement.Base = App.Vector(0, 0, 0)
    t = doc.addObject("Sketcher::SketchObject", "Target")
    doc.recompute()
    try:
        t.addExternal(lk.Name, "Edge1"); doc.recompute()
        res[name] = ("ok", len(t.ExternalGeometry), t.State)
    except Exception as e:
        res[name] = ("FAIL", str(e))
    print(name, res[name], flush=True)
fails = [k for k, v in res.items() if v[0] == "FAIL"]
print(("REPRODUCED: addExternal from a Link fails: " + str(fails)) if fails else "NOT_REPRODUCED")
