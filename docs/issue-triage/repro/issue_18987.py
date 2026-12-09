# Issue 18987: Pad "up to face" (BB outer cylinder) works at OD 130 but gives null shape at OD 128
import os
import FreeCAD as App
fn=os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/18987/bike.FCStd'
def run(dia, rev=False):
    doc=App.openDocument(fn)
    s1=doc.getObject('Sketch001'); s1.setDatum(3, App.Units.Quantity('%g mm'%dia))
    p=doc.getObject('Pad001'); bb=doc.getObject('Pad')
    p.Type='UpToFace'; p.Reversed=rev
    doc.recompute()
    face=[i for i,f in enumerate(bb.Shape.Faces) if f.Surface.__class__.__name__=='Cylinder' and abs(f.Surface.Radius-dia/2)<1e-6][0]
    p.UpToFace=(bb,['Face%d'%(face+1)])
    doc.recompute()
    r=(p.getStatusString(), p.Shape.isNull(), None if p.Shape.isNull() else round(p.Shape.Volume,3), p.AddSubShape.isNull() or round(p.AddSubShape.Volume,3))
    App.closeDocument(doc.Name); return r
res={}
for dia in (130,128):
    for rev in (False,True):
        res[(dia,rev)]=run(dia,rev); print('OD',dia,'Reversed',rev,'->',res[(dia,rev)])
ok130=any(res[(130,r)][0]=='Valid' for r in (False,True))
ok128=any(res[(128,r)][0]=='Valid' for r in (False,True))
if ok130 and not ok128:
    print("REPRODUCED: up-to-face pad works at OD 130 but fails at 128")
elif ok130 and ok128:
    print("NOT_REPRODUCED: up-to-face pad works at both 130 and 128")
else:
    print("NOT_REPRODUCED (inconclusive): pad fails already at 130 in this setup")
