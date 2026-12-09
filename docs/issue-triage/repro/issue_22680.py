# Issue 22680: PartDesign Boolean Union FrontCase <- PalmCurve fails with Null shape, reverse works
import os
import FreeCAD as App, sys
fn=os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/22680/RetroPie_rebuild_test_04.FCStd'
def bodies(doc):
    return {o.Label:o for o in doc.Objects if o.TypeId=='PartDesign::Body'}
def trial(target, tool, op='Fuse'):
    doc=App.openDocument(fn)
    doc.recompute()
    b=bodies(doc)
    T=b[target]; S=b[tool]
    bo=T.newObject('PartDesign::Boolean','Boolean')
    bo.Type=op
    bo.addObjects([S]) if hasattr(bo,'addObjects') else setattr(bo,'Group',[S])
    doc.recompute()
    st=bo.getStatusString(); ok=(not bo.Shape.isNull()) and 'Invalid' not in bo.State
    vol=bo.Shape.Volume if not bo.Shape.isNull() else None
    App.closeDocument(doc.Name)
    return ok,st,vol,bo.State if False else None
doc=App.openDocument(fn); doc.recompute()
print("bodies:", {k:(v.Name, v.Shape.isValid() if not v.Shape.isNull() else 'null') for k,v in bodies(doc).items()})
App.closeDocument(doc.Name)
res={}
for tgt,tool in [('FrontCase','PalmCurve'),('PalmCurve','FrontCase')]:
    for op in ('Fuse','Cut','Common'):
        r=trial(tgt,tool,op); res[(tgt,op)]=r
        print(tgt,'<-',tool,op,'ok=%s'%r[0],'status=%r'%r[1],'vol=%s'%r[2])
if not res[('FrontCase','Fuse')][0] and res[('PalmCurve','Fuse')][0]:
    print("REPRODUCED: Fuse into FrontCase fails while the reverse works")
elif not res[('FrontCase','Fuse')][0]:
    print("REPRODUCED (partly): Fuse into FrontCase fails (reverse also fails)")
else:
    print("NOT_REPRODUCED: Fuse into FrontCase works")
