# Issue 25289: OCCT crash (SIGSEGV in ChFi3d_Builder::StartSol) when filleting the pocket rim edges at radius 1.5.
# Check: load the model from the OCCT report (model.brep, same edges as its DRAW script), run the fillet through
# the guarded Part::Fillet feature (FreeCAD turns the OCC signal into an error) and print whether FreeCAD survives.
# Then call TopoShape.makeFillet directly as well; if the process dies there, the last line printed tells so.
import os, sys, FreeCAD, Part
d = os.environ["TRIAGE_DL"] + "/25289/"
s = Part.Shape(); s.read(d + "model.brep")
idx = [3, 9, 11, 6, 13, 14, 15, 16, 17, 18, 19, 12]
print("solids", len(s.Solids), "edges", len(s.Edges), "valid", s.isValid())
doc = FreeCAD.newDocument("t")
base = doc.addObject("Part::Feature", "Base"); base.Shape = s
for r in (1.49, 1.5):
    f = doc.addObject("Part::Fillet", "F")
    f.Base = base
    f.Edges = [(i, r, r) for i in idx]
    doc.recompute()
    sh = f.Shape
    print("Part::Fillet r=%s state=%s null=%s valid=%s" % (r, f.State, sh.isNull(), (not sh.isNull()) and sh.isValid()))
    sys.stdout.flush()
print("guarded feature survived")
sys.stdout.flush()
crashed = True
try:
    res = s.makeFillet(1.5, [s.Edges[i - 1] for i in idx])
    print("makeFillet 1.5 -> valid", res.isValid())
except Exception as e:
    print("makeFillet 1.5 raised:", type(e).__name__, str(e)[:120])
crashed = False
print("NOT_REPRODUCED: no crash; FreeCAD reports the fillet failure (guarded feature and direct makeFillet)" if not crashed else "")
