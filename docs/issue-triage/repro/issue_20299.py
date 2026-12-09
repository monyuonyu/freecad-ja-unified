# Issue 20299: importXLSX drops "shared" (dragged) formulas: cells E5,E6 empty
import FreeCAD as App, sys, os
import importXLSX
path=os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/20299/bug_demo.xlsx'
doc=App.newDocument("x")
importXLSX.insert(path, doc.Name)
doc.recompute()
sh=[o for o in doc.Objects if o.TypeId=='Spreadsheet::Sheet'][0]
bad=[]
for r in range(1,8):
    a=sh.getContents('A%d'%r); e=sh.getContents('E%d'%r)
    print(r, repr(a), repr(e))
    if a and a.startswith('=') and not e:
        bad.append('E%d'%r)
if bad:
    print("REPRODUCED: cells with dragged (shared) formulas are empty:", bad)
else:
    print("NOT_REPRODUCED: all E cells have formulas")
