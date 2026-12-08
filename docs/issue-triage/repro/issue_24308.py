# Issue 24308: Draft circle/arc loses its geometry in strict IFC mode. Strict-IFC
# conversion is export + import; upstream fix #31598 (importIFCHelper.get2DShape)
# makes the importer read IfcTrimmedCurve inside IfcCompositeCurve.
# Same check as upstream's new test TestIfcExportImport2D.
import os, tempfile, FreeCAD as App, Draft
from importers import exportIFC
from nativeifc import ifc_import
doc = App.newDocument("t")
cir = Draft.make_circle(50)
arc = Draft.make_circle(60, startangle=0, endangle=90)
r1 = Draft.make_rectangle(60, 40)
r2 = Draft.make_rectangle(80, 60); r2.FilletRadius = 10
doc.recompute()
fn = os.path.join(tempfile.mkdtemp(), "t.ifc")
exportIFC.export([cir, arc, r1, r2], fn)
ifc_import.insert(fn, doc.Name, strategy=2, shapemode=0, switchwb=None, silent=True, singledoc=False)
objs = Draft.getObjectsOfType(doc.Objects, "IfcAnnotation")
for o in objs:
    print(o.Label, "edges:", len(o.Shape.Edges))
total = sum(len(o.Shape.Edges) for o in objs)
print("total edges", total, "(expected 14: circle 1 + arc 1 + rect 4 + filleted rect 8)")
print("REPRODUCED: circular edges lost on IFC round trip" if total != 14 else "NOT_REPRODUCED")
