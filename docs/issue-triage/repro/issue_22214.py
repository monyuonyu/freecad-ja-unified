# Issue 22214: C++ DXF importer with "paper space objects" imports only one of several layouts
import os
import FreeCAD as App, Import, re
fn=os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/22214/sample-arch-multiple-layoute.dxf'
# --- count entities per layout directly from the DXF text
lines=open(fn,encoding='latin-1').read().splitlines()
pairs=[(lines[i].strip(),lines[i+1].strip()) for i in range(0,len(lines)-1,2)]
section=None; block=None; counts={}; ent=None; ps_ent=0
for k,(c,v) in enumerate(pairs):
    if c=='0' and v=='SECTION': section=pairs[k+1][1]; continue
    if section=='BLOCKS':
        if c=='0' and v=='BLOCK': block=''; continue
        if block=='' and c=='2': block=v; counts.setdefault(v,0); continue
        if c=='0' and v=='ENDBLK': block=None; continue
        if c=='0' and block and block.upper().startswith('*PAPER_SPACE'): counts[block]+=1
    if section=='ENTITIES':
        if c=='0': ent=v
        if c=='67' and v=='1': ps_ent+=1
layouts={b:n for b,n in counts.items() if b.upper().startswith('*PAPER_SPACE')}
print("paper-space entities in ENTITIES section (active layout):",ps_ent)
print("layout blocks in BLOCKS section:",layouts)
p=App.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft")
def imp(layout):
    p.SetBool("dxflayout",layout); p.SetBool("dxfUseLegacyImporter",False)
    doc=App.newDocument("L%d"%layout)
    Import.readDXF(fn,doc.Name,False,"User parameter:BaseApp/Preferences/Mod/Draft")
    doc.recompute()
    n=len([o for o in doc.Objects if hasattr(o,'Shape')])
    App.closeDocument(doc.Name); return n
n0=imp(False); n1=imp(True)
print("objects imported: layouts off =",n0," layouts on =",n1," added by layouts =",n1-n0)
others=sum(n for b,n in layouts.items() if b.upper()!='*PAPER_SPACE')
if others>0 and (n1-n0) <= ps_ent:
    print("REPRODUCED: only the active layout's paper-space entities (%d) are imported; %d entities of the other layouts are skipped"%(ps_ent,others))
else:
    print("NOT_REPRODUCED: added %d objects (active %d, others %d)"%(n1-n0,ps_ent,others))
