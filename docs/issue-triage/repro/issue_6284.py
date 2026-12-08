# Issue 6284: Std_MergeProjects twice -> label references (<<Cube>>) in expressions are not renamed
# to the second copy when the Label differs from the Name (Box labelled "Cube").
import FreeCAD, os
src = os.path.join(os.environ["TRIAGE_DL"], "6284", "box.FCStd")
doc = FreeCAD.newDocument("m")
doc.mergeProject(src)
doc.mergeProject(src)
doc.recompute()
cyls = sorted([o for o in doc.Objects if o.TypeId == "Part::Cylinder"], key=lambda o: o.Name)
bad = False
for o in cyls:
    ex = dict(o.ExpressionEngine)
    print(o.Name, o.Label, ex)
c2 = cyls[-1]
ex = dict(c2.ExpressionEngine)
boxes = {o.Name: o.Label for o in doc.Objects if o.TypeId == "Part::Box"}
print("boxes", boxes)
r = ex.get("Radius", "")
h = ex.get("Height", "")
# second cylinder should reference the second copies: label of Box001 and BoxFromCode001
lbl_box2 = boxes.get("Box001")
print("second copy of Box has label", lbl_box2)
if ("<<%s>>" % lbl_box2) not in r and "Box001" not in r:
    bad = True
print("REPRODUCED (second merged cylinder Radius still points to %r)" % r if bad else "NOT_REPRODUCED")
