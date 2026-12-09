# Issue 16227: Part Union of a Draft link array and a Sweep: AttributeError ShapeAppearance + "Resulting shape is invalid".
# Run in the GUI (needs ViewObjects). Log -> /tmp/b40/16227.log
import os
import FreeCAD as App, FreeCADGui as Gui, traceback
from PySide import QtCore
L = open("/tmp/b40/16227.log", "w")
def P(*a): L.write(" ".join(map(str, a)) + "\n"); L.flush()
res = []
try:
    d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/16227/fan.FCStd"); d.recompute()
    arr = d.getObject("Array"); sw = d.getObject("Sweep")
    P("array viewprovider", type(arr.ViewObject).__name__, getattr(arr, "ExpandArray", None), "solids", len(arr.Shape.Solids))
    from BOPTools import BOPFeatures
    try:
        f = BOPFeatures.BOPFeatures(d).make_multi_fuse(["Array", "Sweep"])
    except AttributeError as e:
        res.append("AttributeError: %s" % e); f = d.getObject("Fusion")
    d.recompute()
    s = f.Shape
    P("fusion", f.Name, f.State, "null", s.isNull(), "valid", None if s.isNull() else s.isValid(), "solids", 0 if s.isNull() else len(s.Solids))
    if "Invalid" in f.State or s.isNull() or not s.isValid(): res.append("fusion invalid: %s" % f.State)
    # also plain OCC
    try:
        g = arr.Shape.fuse(sw.Shape); P("direct fuse valid", g.isValid(), "solids", len(g.Solids))
    except Exception as e: P("direct fuse failed", e)
except Exception:
    P(traceback.format_exc())
P(("REPRODUCED: " + "; ".join(res)) if res else "NOT_REPRODUCED: union works and is valid")
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: __import__("os")._exit(0))
