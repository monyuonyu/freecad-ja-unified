# Issue 34910: IGES import creates no objects in the weekly (after upstream fffb6ee12 made
# Import/InitGui.py route "IGES (...)" to ImportGui).
# Check (GUI): write a box to IGES, then import it with the module registered for IGES
# (FreeCAD.getImportType("iges")) and also with ImportGui.insert directly; count new objects.
import FreeCAD as App, FreeCADGui as Gui, Part, os, tempfile, sys
def out(*a): os.write(1, (" ".join(str(x) for x in a) + "\n").encode())
path = os.path.join(tempfile.mkdtemp(), "box.iges")
Part.makeBox(10, 20, 30).exportIges(path)
out("registered for iges:", App.getImportType("iges"))
res = {}
mods = list(App.getImportType("iges")) + ["ImportGui"]
for mod in dict.fromkeys(mods):
    doc = App.newDocument("t_" + mod)
    try:
        m = __import__(mod)
        m.insert(path, doc.Name)
        doc.recompute()
    except Exception as e:
        out(mod, "raised", repr(e))
    shapes = [o for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull()]
    vol = sum(o.Shape.Volume for o in shapes if o.Shape.Solids)
    out(mod, "objects", [o.TypeId for o in doc.Objects], "volume %.1f" % vol)
    res[mod] = len(doc.Objects) > 0 and abs(vol - 6000) < 1e-3 or any(o.Shape.Faces for o in shapes)
out(res)
if not all(res.values()):
    out("REPRODUCED (IGES import made no geometry via %s)" % [k for k, v in res.items() if not v])
else:
    out("NOT_REPRODUCED (IGES import gives geometry through the registered module and through ImportGui)")
sys.stdout.flush()
os._exit(0)
