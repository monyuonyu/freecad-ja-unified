# Issue 17718: Part Connect / Compound / BooleanFragments / Slice results are not put into the App::Part
# that contains the inputs (Fusion/Cut/Common/Section are). Run with GUI FreeCAD.
import FreeCAD as App, FreeCADGui as Gui, Part
from PySide import QtCore
_log = open('/tmp/b41_17718.log', 'w')
def print(*a, **k):
    _log.write(' '.join(str(x) for x in a) + '\n'); _log.flush()
def run():
    try:
        Gui.activateWorkbench("PartWorkbench")
        res = {}
        for cmd in ("Part_Fuse", "Part_JoinConnect", "Part_Compound", "Part_BooleanFragments"):
            doc = App.newDocument("t")
            p = doc.addObject("App::Part", "Part")
            a = doc.addObject("Part::Box", "A"); b = doc.addObject("Part::Box", "B")
            b.Placement.Base = App.Vector(5, 5, 0)
            p.addObject(a); p.addObject(b); doc.recompute()
            before = set(o.Name for o in doc.Objects)
            Gui.Selection.clearSelection(); Gui.Selection.addSelection(a); Gui.Selection.addSelection(b)
            Gui.runCommand(cmd, 0); QtCore.QCoreApplication.processEvents(); doc.recompute()
            new = [o for o in doc.Objects if o.Name not in before]
            top = [o for o in new if o.getParent() is None or o.getParent().Name != "Part"]
            # result = new object that has A or B in its OutList
            r = [o for o in new if a in o.OutList or b in o.OutList]
            inside = bool(r) and r[0].getParent() is not None and r[0].getParent().Name == "Part"
            res[cmd] = inside
            print(cmd, "result:", [o.Name for o in r], "parent:", r[0].getParent().Name if r and r[0].getParent() else None)
            App.closeDocument(doc.Name)
        bad = [c for c, v in res.items() if not v]
        if res.get("Part_Fuse") and bad:
            print("REPRODUCED: result not placed in the inputs' App::Part for", bad)
        else:
            print("NOT_REPRODUCED", res)
    except Exception:
        import traceback; print(traceback.format_exc())
    import os; os._exit(0)
QtCore.QTimer.singleShot(1500, run)
