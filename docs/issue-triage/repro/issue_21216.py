# Issue 21216: Body passes check(True) but the STEP export/re-import has BOP errors
import FreeCAD as App, Part, Import, tempfile, os
tmp=tempfile.mkdtemp()
res=[]
for fn in ('step_geometry_issues.FCStd','geometry_issue_2.FCStd'):
    doc=App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/21216/'+fn)
    doc.recompute()
    for b in [o for o in doc.Objects if o.TypeId=='PartDesign::Body']:
        def chk(sh):
            try: sh.check(True); return 'ok'
            except Exception as e: return 'BAD(%d lines) %s'%(len(str(e).splitlines()), sorted(set(l.strip() for l in str(e).splitlines()[1:])))
        c0=chk(b.Shape)
        out=os.path.join(tmp,b.Name+'.step')
        Import.export([b],out)
        s=Part.Shape(); s.read(out)
        c1=chk(s)
        print(fn,b.Label,'body:',c0,'reimported:',c1)
        res.append((c0,c1))
    App.closeDocument(doc.Name)
if any(c0=='ok' and c1!='ok' for c0,c1 in res):
    print("REPRODUCED: body checks ok but STEP round trip has BOP errors")
else:
    print("NOT_REPRODUCED: STEP round trip passes BOP check where the body does")
