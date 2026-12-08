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

        def test_cancel(self):
            src = self.add_source()
            cancels = {
                "escape": lambda: self.key_click(self.viewport, QtCore.Qt.Key_Escape),
                "right click": lambda: self.right_click(self.viewport, self.viewport.rect().center()),
            }
            for name in ("DistanceX", "Coincident", "Horizontal"):
                for cname, act in cancels.items():
                    Gui.Selection.clearSelection()
                    Gui.runCommand("Sketcher_Constrain" + name)
                    Gui.Selection.addSelection(self.doc.Name, src.Name, "Vertex1"); self.flush_gui()
                    n1 = self.ext_count()
                    act(); self.flush_gui(50)
                    n2 = self.ext_count()
                    out.append("%s / %s: externals after pick=%d after cancel=%d" % (name, cname, n1, n2))
                    # leave the tool and clean up for the next round
                    self.key_click(self.viewport, QtCore.Qt.Key_Escape); self.flush_gui(30)
                    while self.ext_count():
                        self.sketch.delExternal(0); self.doc.recompute()
                    self.doc.clearUndos()

        def test_undo_then_horizontal(self):
            src = self.add_source()
            Gui.Selection.clearSelection()
            Gui.runCommand("Sketcher_ConstrainDistanceX")
            Gui.Selection.addSelection(self.doc.Name, src.Name, "Vertex1"); self.flush_gui()
            self.doc.undo(); self.flush_gui(50)
            Gui.runCommand("Sketcher_ConstrainHorizontal"); self.flush_gui(100)
            self.key_click(self.viewport, QtCore.Qt.Key_Escape); self.flush_gui(50)
            out.append("undo then Horizontal: no crash (externals=%d)" % self.ext_count())

    suite = unittest.TestSuite([Repro("test_cancel"), Repro("test_undo_then_horizontal")])
    res = unittest.TextTestRunner(verbosity=0).run(suite)
    for t, tb in res.errors + res.failures:
        out.append("TEST ERROR %s: %s" % (t, tb.strip().splitlines()[-1]))
    left = [l for l in out if "after cancel=" in l and not l.endswith("after cancel=0")]
    picked = [l for l in out if "after pick=1" in l]
    if not picked:
        out.append("NOT_REPRODUCED (the pick did not create external geometry; check the test steps)")
    elif left:
        out.append("REPRODUCED: cancelling the constraint tool leaves the picked external geometry (%d of %d cases)" % (len(left), len([l for l in out if "after cancel=" in l])))
    else:
        out.append("NOT_REPRODUCED: the picked external geometry is removed on cancel")
except Exception:
    out.append("ERROR " + traceback.format_exc())
print("\n".join(out))
open(os.path.join(tempfile.gettempdir(), "issue_34415_out.txt"), "w").write("\n".join(out))
os._exit(0)
