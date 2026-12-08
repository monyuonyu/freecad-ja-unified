# Issue 25150: exporting a single App::Part (placement x=50) to STEP loses the Part's placement.
import FreeCAD as App, Part, Import, tempfile, os
doc = App.newDocument("s")
p = doc.addObject("App::Part", "Part")
b = doc.addObject("Part::Box", "Cube"); p.addObject(b)
p.Placement.Base = App.Vector(50, 0, 0)
doc.recompute()
expected = Part.getShape(p).BoundBox
tmp = tempfile.mkdtemp()
res = {}
# keepPlacement=True is the "Export single object placement" option; it should keep x=50.
# A plain Box (not in a Part) with the same placement is the control case.
ctrl = doc.addObject("Part::Box", "Ctrl"); ctrl.Placement.Base = App.Vector(50, 0, 0); doc.recompute()
for legacy in (False, True, "ctrl"):
    f = os.path.join(tmp, "out_%s.step" % legacy)
    if legacy == "ctrl":
        Import.export([ctrl], f, legacy=False, keepPlacement=True)
    else:
        Import.export([p], f, legacy=legacy, keepPlacement=True)
    d2 = App.newDocument("r%s" % legacy)
    Import.insert(f, d2.Name)
    d2.recompute()
    shapes = [Part.getShape(o) for o in d2.Objects if o.isDerivedFrom("Part::Feature")]
    bb = App.BoundBox()
    for s in shapes:
        if not s.isNull(): bb.add(s.BoundBox)
    res[legacy] = bb
    print("legacy=%s expected XMin %.3f  reimported XMin %.3f" % (legacy, expected.XMin, bb.XMin))
# The verdict is on the default exporter (ExportOCAF2, legacy=False). The legacy exporter
# (ExportOCAF, "Use legacy exporter") sets the location on the root assembly, which STEP cannot
# store; it is printed for information only (not fixed with #25150).
if abs(res[True].XMin - expected.XMin) > 1e-6:
    print("note: the legacy exporter still loses the placement (XMin %.3f)" % res[True].XMin)
if abs(res[False].XMin - expected.XMin) > 1e-6:
    print("REPRODUCED: placement lost by the default exporter (legacy=False)")
else:
    print("NOT_REPRODUCED: re-imported cube sits at x=50 with the default exporter")
