# Issue 21832: Part Fusion of a Draft polar array (of an Offset of a ruled surface) and a Sweep fails
import os
import FreeCAD as App, Part
doc=App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/21832/Archimedes2.FCStd')
doc.recompute()
for o in doc.Objects:
    if hasattr(o,'Shape') and o.TypeId!='Sketcher::SketchObject':
        sh=o.Shape
        print(o.Name,o.Label,o.TypeId,o.getStatusString(),'null' if sh.isNull() else ('valid=%s bopcheck=%s'%(sh.isValid(), (lambda: (sh.check(True),True)[1])() if False else '')))
fus=[o for o in doc.Objects if o.TypeId in ('Part::MultiFuse','Part::Fuse')]
print("fusions:",[(f.Name,f.getStatusString(),f.Shape.isNull()) for f in fus])
if fus and any(f.Shape.isNull() or 'Valid'!=f.getStatusString() for f in fus):
    print("REPRODUCED: fusion fails:", [(f.Name,f.getStatusString()) for f in fus])
elif fus:
    print("NOT_REPRODUCED: fusion is valid")
else:
    print("NOT_REPRODUCED (no fusion object in file)")
f=fus[0]
print("Fusion inputs:",[s.Name for s in f.Shapes], "solids:",len(f.Shape.Solids),"vol:",f.Shape.Volume, "sum inputs:",sum(s.Shape.Volume for s in f.Shapes))
for n in ('Offset','Array'):
    try:
        doc.getObject(n).Shape.check(True); print(n,"BOP check: OK")
    except Exception as e:
        print(n,"BOP check fails:",str(e)[:200])
