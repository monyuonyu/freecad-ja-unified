# Issue 25868: changing the PartDesign Fillet radius on the reporter's spool holder crashed FreeCAD
# (SIGSEGV in TopOpeBRepBuild); upstream now says the crash is fixed in OCCT (#1430) but the fillet
# still self-intersects above ~1.65 mm (OCCT #1821).
# Check: set Fillet.Radius to several values, recompute, and print whether FreeCAD survives and whether
# the result is a valid single solid.
import os, sys, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/25868/spool-holder.FCStd")
doc.recompute()
f = doc.getObject("Fillet")
bad = []
for r in (1.0, 1.6, 1.7, 2.0, 2.5, 3.0):
    f.Radius = r
    doc.recompute()
    sh = f.Shape
    ok = f.isValid() and not sh.isNull() and sh.isValid() and len(sh.Solids) == 1
    chk = ""
    if not sh.isNull():
        try:
            sh.check(True)
        except Exception as e:
            chk = str(e).splitlines()[0][:80]
    print("r=%.2f state=%s solids=%d valid=%s check=%s" % (r, f.State, 0 if sh.isNull() else len(sh.Solids), (not sh.isNull()) and sh.isValid(), chk or "ok"))
    sys.stdout.flush()
    if not ok or chk:
        bad.append(r)
print("no crash")
if bad:
    print("REPRODUCED: no crash, but the fillet is invalid/failed at r=%s" % bad)
else:
    print("NOT_REPRODUCED: no crash and every radius gives a valid solid")
