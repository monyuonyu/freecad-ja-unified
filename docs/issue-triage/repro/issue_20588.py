# Issue 20588: STEP export of a valid solid (Cut025 of the reduced testcase) gives an invalid shell.
# The file needs the Curves addon to recompute; the saved shapes are used as they are.
import FreeCAD as App, Part, Import, tempfile, os
src = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_20588/reduced testcase.FCStd"
d = App.openDocument(src)
o = d.getObject("Cut025"); sh = o.Shape
print("in FreeCAD: valid=%s solids=%d V=%.3f" % (sh.isValid(), len(sh.Solids), sh.Volume))
t = tempfile.mkdtemp(); f = os.path.join(t, "out.step")
Import.export([o], f)
back = Part.read(f)
print("re-read STEP: type=%s valid=%s solids=%d shells=%d" % (back.ShapeType, back.isValid(), len(back.Solids), len(back.Shells)))
bad = []
try:
    bad = [str(x) for x in back.check(True) or []]
except Exception as e:
    bad = [str(e)]
print("check:", bad[:3])
# also Part's own STEP writer
f2 = os.path.join(t, "out2.step"); sh.exportStep(f2); b2 = Part.read(f2)
print("Part exportStep re-read: valid=%s solids=%d" % (b2.isValid(), len(b2.Solids)))
if not back.isValid() or not back.Solids:
    print("REPRODUCED: the exported STEP is not a valid solid although the shape in FreeCAD is")
else:
    print("NOT_REPRODUCED: the STEP re-reads as a valid solid")
try:
    sh.check(True); print("BOP check of the shape in FreeCAD: no errors")
except Exception as e:
    print("BOP check of the shape in FreeCAD:", str(e).replace("\n", " ")[:200])
