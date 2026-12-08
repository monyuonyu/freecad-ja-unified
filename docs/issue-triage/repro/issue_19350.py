# Issue 19350: the InertialCS "axis of symmetry" warning does not say which object raised it.
import FreeCAD as App, Part, os, tempfile
tmp = tempfile.mkstemp(suffix=".log")[1]
fd = os.open(tmp, os.O_WRONLY | os.O_TRUNC); s1, s2 = os.dup(1), os.dup(2); os.dup2(fd, 1); os.dup2(fd, 2)
try:
    d = App.newDocument("t")
    b = d.addObject("PartDesign::Body", "Body")
    box = b.newObject("PartDesign::AdditiveBox", "Box"); d.recompute()
    lcs = b.newObject("PartDesign::CoordinateSystem", "MyUniqueLCS")
    top = [i+1 for i, f in enumerate(box.Shape.Faces) if abs(f.CenterOfMass.z - box.Height.Value) < 1e-6][0]
    lcs.AttachmentSupport = [(box, "Face%d" % top)]; lcs.MapMode = "InertialCS"
    d.recompute()
    App.Console.PrintMessage("")
finally:
    os.dup2(s1, 1); os.dup2(s2, 2); os.close(fd)
log = open(tmp).read(); os.remove(tmp)
lines = [l for l in log.splitlines() if "axis of symmetry" in l]
print("warning lines:", lines)
if lines and not any("MyUniqueLCS" in l for l in lines): print("REPRODUCED: warning printed without the object name")
elif lines: print("NOT_REPRODUCED: warning names the object")
else: print("NOT_REPRODUCED: no InertialCS warning seen at all (setup differs?)")
