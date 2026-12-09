# Issue 21540: TechDraw drawing made in 0.20.1 opens with broken section view and dimensions
import FreeCAD as App, os, sys, tempfile
fn=os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/21540/older_drawings.FCStd'
logf=tempfile.mktemp()
fd1,fd2=os.dup(1),os.dup(2); f=os.open(logf,os.O_WRONLY|os.O_CREAT|os.O_TRUNC); os.dup2(f,1); os.dup2(f,2)
try:
    doc=App.openDocument(fn); doc.recompute()
finally:
    sys.stdout.flush(); os.dup2(fd1,1); os.dup2(fd2,2); os.close(f)
out=open(logf).read()
errs=[l for l in out.splitlines() if 'reference is a' in l or 'corrupt' in l or 'section CS' in l or 'not valid' in l]
for l in sorted(set(errs)): print(" ",l[:160])
bad=[(o.Name,o.getStatusString()) for o in doc.Objects if 'Invalid' in o.State or 'Error' in o.State]
print("invalid objects:",bad)
if errs or bad:
    print("REPRODUCED: dimension/section errors when opening the 0.20.1 drawing")
else:
    print("NOT_REPRODUCED")
