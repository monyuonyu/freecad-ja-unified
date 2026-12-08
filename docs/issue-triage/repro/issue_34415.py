# Issue 34415 / PR 34444: in a sketch, start Sketcher_ConstrainDistanceX (or Coincident / Horizontal), pick a
# vertex of another object (external geometry is created on the fly), then cancel with Esc or a right click.
# The new external geometry should be removed again, as Sketcher_Dimension already does.
# Also checks the crash named in the PR: pick an external, Ctrl+Z (doc.undo), then start Horizontal.
# Run in the GUI (xvfb). Uses the Sketcher GUI test helpers shipped with FreeCAD.
import os, tempfile, traceback, unittest
import FreeCAD as App, FreeCADGui as Gui
import Part
from PySide import QtCore

out = []
OUTF = os.path.join(tempfile.gettempdir(), "issue_34415_out.txt")
open(OUTF, "w").close()
def log(line):  # written at once, so a crash still leaves the steps before it
    out.append(line)
    with open(OUTF, "a") as f:
        f.write(line + "\n")
try:
    from SketcherTests.TestConstraintCommandsGui import TestConstraintCommandsGui

    class Repro(TestConstraintCommandsGui):
        def add_source(self):
            src = self.doc.addObject("Part::Feature", "ExternalLine")
            src.Shape = Part.makeLine(App.Vector(-20, -25, 0), App.Vector(-10, -15, 0))
            self.doc.recompute(); self.doc.clearUndos()
            return src

        def ext_count(self):
            return sum(len(n) for _, n in self.sketch.ExternalGeometry)

        def test_cancel(self):  # one new document per case (setUp)
            src = self.add_source()
            name, cname = self.case
            Gui.Selection.clearSelection()
            Gui.runCommand("Sketcher_Constrain" + name)
            Gui.Selection.addSelection(self.doc.Name, src.Name, "Vertex1"); self.flush_gui()
            n1 = self.ext_count()
            if cname == "escape":
                self.key_click(self.viewport, QtCore.Qt.Key_Escape)
            else:
                self.right_click(self.viewport, self.viewport.rect().center())
            self.flush_gui(50)
            log("%s / %s: externals after pick=%d after cancel=%d" % (name, cname, n1, self.ext_count()))
            self.key_click(self.viewport, QtCore.Qt.Key_Escape); self.flush_gui(30)

        def test_undo_then_horizontal(self):
            src = self.add_source()
            Gui.Selection.clearSelection()
            Gui.runCommand("Sketcher_ConstrainDistanceX")
            Gui.Selection.addSelection(self.doc.Name, src.Name, "Vertex1"); self.flush_gui()
            log("undo then Horizontal: picked, now undo")
            self.doc.undo(); self.flush_gui(50)
            log("undo then Horizontal: undone, now start Horizontal")
            Gui.runCommand("Sketcher_ConstrainHorizontal"); self.flush_gui(100)
            self.key_click(self.viewport, QtCore.Qt.Key_Escape); self.flush_gui(50)
            log("undo then Horizontal: no crash (externals=%d)" % self.ext_count())

    tests = []
    for name in ("DistanceX", "Coincident", "Horizontal"):
        for cname in ("escape", "right click"):
            t = Repro("test_cancel"); t.case = (name, cname); tests.append(t)
    suite = unittest.TestSuite(tests)
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    for t, tb in res.errors + res.failures:
        log("TEST ERROR %s: %s" % (t, tb.strip().splitlines()[-1]))
    left = [l for l in out if "after cancel=" in l and not l.endswith("after cancel=0")]
    picked = [l for l in out if "after pick=1" in l]
    if not picked:
        log("NOT_REPRODUCED (the pick did not create external geometry; check the test steps)")
    elif left:
        log("REPRODUCED: cancelling the constraint tool leaves the picked external geometry (%d of %d cases)" % (len(left), len([l for l in out if "after cancel=" in l])))
    else:
        log("NOT_REPRODUCED: the picked external geometry is removed on cancel")
    # last, the crash named in PR 34444; if FreeCAD dies here the file ends at "now start Horizontal"
    res = unittest.TextTestRunner(verbosity=0).run(unittest.TestSuite([Repro("test_undo_then_horizontal")]))
    for t, tb in res.errors + res.failures:
        log("TEST ERROR %s: %s" % (t, tb.strip().splitlines()[-1]))
except Exception:
    log("ERROR " + traceback.format_exc())
print("\n".join(out))
os._exit(0)
