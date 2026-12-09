# Issue 25283: after deleting a feature before a PartDesign Boolean cut, the Boolean
# result is wrong until something forces it to recompute again.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/25283/boolean-recompute-bug.FCStd")
doc.recompute()
def rep(tag):
    b = doc.Boolean
    s = b.Shape
    print("%-28s Boolean state=%s valid=%s vol=%.2f faces=%d" % (tag, b.State, s.isValid(), s.Volume, len(s.Faces)))
    return (s.isValid(), round(s.Volume, 2), len(s.Faces))
r0 = rep("after full recompute")
body = doc.getObject("Body001")
conduit = doc.Pocket002
# Delete "Conduit" the way the GUI does: remove from body, then from doc
body.removeObject(conduit)
doc.removeObject(conduit.Name)
doc.recompute()
r1 = rep("after deleting Conduit")
# force everything to recompute
for o in doc.Objects:
    o.touch()
doc.recompute()
r2 = rep("after touching all + recompute")
# compare with direct boolean computation
tool = doc.Clone.Shape
base = doc.Pocket.Shape
ref = base.cut(tool)
print("direct Pocket.cut(Clone): valid=%s vol=%.2f" % (ref.isValid(), ref.Volume))
if r1 != r2 or not r1[0]:
    print("REPRODUCED: Boolean after deletion differs from forced recompute or is invalid")
else:
    print("NOT_REPRODUCED: Boolean after deletion equals the forced recompute result and is valid")
