# Issue 18888: Sketch dumpContent/restoreContent prints
# "Reading failed from embedded file: Sketch.InternalShape.bin"
import FreeCAD as App, Part, Sketcher, io, sys, os, tempfile
msgs=[]
class Obs:
    def __init__(self): pass
    def onMessage(self,*a): pass
logf=tempfile.mktemp(suffix='.log')
doc=App.newDocument("A")
sk=doc.addObject('Sketcher::SketchObject','Sketch')
# a "slot": two arcs + two lines
sk.addGeometry(Part.LineSegment(App.Vector(0,0,0),App.Vector(10,0,0)))
sk.addGeometry(Part.LineSegment(App.Vector(0,5,0),App.Vector(10,5,0)))
sk.addGeometry(Part.ArcOfCircle(Part.Circle(App.Vector(10,2.5,0),App.Vector(0,0,1),2.5),-1.5708,1.5708))
sk.addGeometry(Part.ArcOfCircle(Part.Circle(App.Vector(0,2.5,0),App.Vector(0,0,1),2.5),1.5708,4.7124))
doc.recompute()
bs=sk.dumpContent()
doc2=App.newDocument("B")
sk2=doc2.addObject('Sketcher::SketchObject','Sketch')
# capture console output via redirect of the C++ console to a file
App.Console.SetStatus("Console","Log",False) if hasattr(App.Console,"SetStatus") else None
import ctypes
# Redirect fd 1/2 to file to catch C++ console prints
sys.stdout.flush(); sys.stderr.flush()
fd1,fd2=os.dup(1),os.dup(2)
f=os.open(logf,os.O_WRONLY|os.O_CREAT|os.O_TRUNC)
os.dup2(f,1); os.dup2(f,2)
try:
    App.Console.PrintWarning('CANARY-WARN\n')
    sk2.restoreContent(bs)
    doc2.recompute()
finally:
    sys.stdout.flush(); sys.stderr.flush()
    os.dup2(fd1,1); os.dup2(fd2,2); os.close(f)
out=open(logf).read()
print("captured:",repr(out[:400]))
print("geometry count:",len(sk2.Geometry))
if "CANARY-WARN" not in out:
    print("NOT_REPRODUCED: console capture did not work (canary missing), result unknown")
elif "Reading failed" in out:
    print("REPRODUCED: warning printed on restoreContent")
else:
    print("NOT_REPRODUCED: no 'Reading failed' warning")
