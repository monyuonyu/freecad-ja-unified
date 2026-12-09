# Issue 24091: STEP export warns "<Import> ExportOCAF2.cpp: obj#Variables has null shape" for objects that never have
# a shape (an App::FeaturePython like Assembly4's Variables, a VarSet) inside an App::Part. Builds such a Part with a
# box, exports it to STEP through Import.export with stderr/stdout captured, and looks for the warning.
import FreeCAD as App, Import, os, tempfile
doc = App.newDocument("t24091")
part = doc.addObject("App::Part", "Part")
box = doc.addObject("Part::Box", "Box"); part.addObject(box)
fp = doc.addObject("App::FeaturePython", "Variables"); part.addObject(fp)
vs = doc.addObject("App::VarSet", "VarSet"); part.addObject(vs)
doc.recompute()
d = tempfile.mkdtemp(); out = os.path.join(d, "t.step"); log = os.path.join(d, "log.txt")
saved = [os.dup(1), os.dup(2)]
fd = os.open(log, os.O_WRONLY | os.O_CREAT)
os.dup2(fd, 1); os.dup2(fd, 2)
try:
    Import.export([part], out)
finally:
    os.dup2(saved[0], 1); os.dup2(saved[1], 2); os.close(fd)
text = open(log).read()
warned = [l for l in text.splitlines() if "has null shape" in l]
has_box = "MANIFOLD_SOLID_BREP" in open(out).read()
print("step has the box:", has_box, "| warnings:", warned, flush=True)
if warned:
    print("REPRODUCED (STEP export warns about shapeless objects: %d lines)" % len(warned))
else:
    print("NOT_REPRODUCED (no null-shape warning for shapeless objects)")
