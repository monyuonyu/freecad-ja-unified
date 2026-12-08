# Issue 18869: "Solving the sketch failed" for a 1 mm circle made with auto-constraints at low zoom.
# Headless check: recompute the reporter's sketch file and look at the solver result.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "18869", "18869.FCStd")
doc = App.openDocument(F)
for s in doc.findObjects("Sketcher::SketchObject"):
    print(s.Name, "geo", [type(g).__name__ for g in s.Geometry], "constraints", [(c.Type, c.First, c.Second, round(c.Value, 4)) for c in s.Constraints])
    r = s.solve(); doc.recompute()
    print("  solve()", r, "status:", s.getStatusString().strip(), "| state", s.State)
    if r != 0 or "Invalid" in s.State: print("REPRODUCED (file only): the saved sketch fails to solve; its auto-constraints put the origin both at the centre and on the rim. Creating the circle in our GUI was not tested.")
    else: print("NOT_REPRODUCED: sketch solves")
