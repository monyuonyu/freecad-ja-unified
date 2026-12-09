# Issue 21864: a body with subtractive helixes cannot be cut (TechDraw section on the XZ plane
# shows a plain projection). Cut the saved Body shape with a half-space box at y=0, as a section does.
import os
import FreeCAD as App, Part, time
t0 = time.time()
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_21864/base testa.FCStd")
bodies = [o for o in d.Objects if o.TypeId == "PartDesign::Body"]
print("opened in %.1fs, bodies %s" % (time.time() - t0, [b.Name for b in bodies]))
b = bodies[0]; sh = b.Shape
print("body: solids %d V=%.3f bbox %s" % (len(sh.Solids), sh.Volume, sh.BoundBox))
bb = sh.BoundBox; m = 10
for name, base, size in [("XZ (y>0 removed)", App.Vector(bb.XMin - m, 0, bb.ZMin - m), App.Vector(bb.XLength + 2*m, bb.YMax + m, bb.ZLength + 2*m)),
                         ("YZ (x>0 removed)", App.Vector(0, bb.YMin - m, bb.ZMin - m), App.Vector(bb.XMax + m, bb.YLength + 2*m, bb.ZLength + 2*m))]:
    box = Part.makeBox(size.x, size.y, size.z, base)
    t1 = time.time()
    try:
        r = sh.cut(box)
        ok = (not r.isNull()) and len(r.Solids) > 0 and r.Volume < sh.Volume - 1e-6
        print("%s: solids %d V=%.3f valid=%s (%.1fs)" % (name, len(r.Solids), r.Volume if not r.isNull() else -1, r.isValid(), time.time() - t1))
    except Exception as e:
        ok = False; print("%s: cut raised %s" % (name, e))
    if name.startswith("XZ"): xz_ok = ok
print("REPRODUCED: the XZ cut of the body fails" if not xz_ok else "NOT_REPRODUCED: the XZ cut of the body works")
