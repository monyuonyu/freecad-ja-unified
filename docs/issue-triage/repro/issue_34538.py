# Issue 34538: with Refine on, the element-name data of a PartDesign body doubles at every feature
# (half-overlapping AdditiveBoxes, the solid stays 6 faces). Build 12 boxes with Refine on and 12 with
# Refine off, print the total size of ElementReverseMap per box and compare growth.
import FreeCAD as App
def run(refine, n=12):
    doc = App.newDocument("RefineNames")
    body = doc.addObject("PartDesign::Body", "Body")
    sizes = []
    for i in range(n):
        box = body.newObject("PartDesign::AdditiveBox", "Box%02d" % i)
        box.Length = box.Width = box.Height = 10
        box.Placement.Base = App.Vector(5 * i, 0, 0)
        box.Refine = refine
        doc.recompute()
        m = box.Shape.ElementReverseMap
        sizes.append(sum(len(k) + len(str(v)) for k, v in m.items()))
    App.closeDocument(doc.Name)
    return sizes
on = run(True); off = run(False)
print("refine on ", on)
print("refine off", off)
if on[-1] > 20 * max(off[-1], 1) and on[-1] > 1.8 * on[-2]:
    print("REPRODUCED (name data grows exponentially with Refine on)")
else:
    print("NOT_REPRODUCED")
