# Issue 33854: the legacy (non-native) IFC importers fail with IfcOpenShell 0.8:
# AttributeError: 'Settings' object has no attribute 'USE_BREP_DATA'.
# CLI. A 1000x1000x1000 mm Arch Structure is exported to IFC with the legacy exporter, then read back with
# importIFCmulticore.insert (what importIFC.insert uses for a file name) and importIFC.insert with an opened
# ifcopenshell file (its own single-core path) into new documents; each must give a solid of the same volume.
import FreeCAD as App, os, sys, tempfile, traceback
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
try:
    import ifcopenshell
except ImportError:
    P("NOT_REPRODUCED (ifcopenshell not available)")
    os._exit(0)
import Arch, Part
from importers import exportIFC, importIFC, importIFCmulticore

P("IfcOpenShell", getattr(ifcopenshell, "version", "?"))
fn = os.path.join(tempfile.mkdtemp(), "t33854.ifc")
doc = App.newDocument("S33854")
s = Arch.makeStructure(length=1000, width=1000, height=1000)
doc.recompute()
exportIFC.export([s], fn)
App.closeDocument(doc.Name)

bad = []
for name, func in (("importIFCmulticore", lambda d: importIFCmulticore.insert(fn, d.Name)),
                   ("importIFC", lambda d: importIFC.insert(ifcopenshell.open(fn), d.Name))):
    d = App.newDocument("I33854" + name)
    App.setActiveDocument(d.Name)
    try:
        func(d)
        d.recompute()
        vols = [o.Shape.Volume for o in d.Objects if hasattr(o, "Shape") and o.Shape.Solids]
        P(name, "solids volumes", [round(v) for v in vols])
        if not any(abs(v - 1e9) < 1e3 for v in vols):
            bad.append(name + ": no 1000 mm cube")
    except Exception as e:
        P(name, "error:", type(e).__name__, e)
        bad.append(name + ": " + type(e).__name__ + " " + str(e))
    App.closeDocument(d.Name)
if bad:
    P("REPRODUCED:", " | ".join(bad))
else:
    P("NOT_REPRODUCED: both legacy importers read the cube back")
os._exit(0)
