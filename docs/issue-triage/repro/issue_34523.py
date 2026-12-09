# Issue 34523: hiding a component inside an Assembly marks the Assembly Touched, so the next
# recompute runs the solver again although nothing changed. Checks the Touched state after
# setting Visibility=False on a part and the number of objects the next recompute touches.
import FreeCAD as App
import JointObject
d = App.newDocument("Vis")
asm = d.addObject("Assembly::AssemblyObject", "Assembly")
jg = asm.newObject("Assembly::JointGroup", "Joints")
b1 = asm.newObject("Part::Box", "B1")
b2 = asm.newObject("Part::Box", "B2")
b2.Placement.Base.x = 20
d.recompute()
j = jg.newObject("App::FeaturePython", "Fixed")
JointObject.Joint(j, 0)
j.Reference1 = [b1, ["Face6", "Vertex7"]]
j.Reference2 = [b2, ["Face6", "Vertex7"]]
d.recompute(); d.recompute()
before = [o.Name for o in d.Objects if "Touched" in o.State]
b2.Visibility = False
after = [o.Name for o in d.Objects if "Touched" in o.State]
n = d.recompute()
print("touched before", before, "after hiding B2", after, "recomputed", n)
if "Assembly" in after:
    print("REPRODUCED: hiding a part touches the Assembly and the next recompute solves it")
else:
    print("NOT_REPRODUCED: hiding a part leaves the Assembly untouched")
