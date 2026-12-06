# Issue 23985: face (as given by the selection) -> toNurbs() -> Faces[0].isValid() segfaults.
# Run each face in a child process so a segfault is observed, not fatal to the test.
import FreeCAD as App, Part, sys, os, subprocess
FILE = "/home/shota/upstream-prep/issue-pilot/dl/23985/t23_segfault_repro.FCStd"
if len(sys.argv) > 2 and sys.argv[-2] == "--child":
    pass
mode = os.environ.get("I23985_CHILD")
if mode:
    objname, sub, how = mode.split(":")
    doc = App.openDocument(FILE); doc.recompute()
    obj = doc.getObject(objname)
    if how == "tess":  # GUI tessellates the shape for display; the selection face then carries a triangulation
        sh = obj.Shape
        sh.tessellate(0.05)
        face = sh.getElement(sub)
        print("CHILD tessellated"); sys.stdout.flush()
    elif how == "sel":   # what Gui.Selection SubObjects gives: sub-element with global placement
        face = Part.getShape(obj, sub, needSubElement=True)
    else:
        face = obj.Shape.getElement(sub)
    nf = face.toNurbs().Faces[0]
    print("CHILD isValid", nf.isValid()); sys.stdout.flush()
    os._exit(0)
doc = App.openDocument(FILE); doc.recompute()
targets = [o for o in doc.Objects if o.TypeId in ("PartDesign::AdditivePipe", "PartDesign::Body")]
print("pipes:", [o.Name for o in targets])
exe = sys.executable if "FreeCADCmd" in sys.executable else "/home/shota/freecad-src/build/release/bin/FreeCADCmd"
crashed = []
for o in targets:
    for i in range(len(o.Shape.Faces)):
        for how in ("sel", "direct", "tess"):
            env = dict(os.environ, I23985_CHILD="%s:Face%d:%s" % (o.Name, i + 1, how))
            r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=120)
            ok = "CHILD isValid" in r.stdout
            print(o.Name, "Face%d" % (i + 1), how, "rc", r.returncode, "ok" if ok else "NO RESULT")
            if not ok:
                crashed.append((o.Name, i + 1, how, r.returncode))
print("REPRODUCED (crash/abort for %s)" % crashed if crashed else "NOT_REPRODUCED (isValid returned for every face, via selection-style and direct access)")
