# Issue 20735: Part Common of a PartDesign feature (Pad) and a Part cube pulls the Pad out of its Body.
import FreeCAD as App, Part
from BOPTools import BOPFeatures
d = App.newDocument("t")
cube = d.addObject("Part::Box", "Cube"); cube.Placement.Base = App.Vector(5, 5, 0)
b = d.addObject("PartDesign::Body", "Body")
box = b.newObject("PartDesign::AdditiveBox", "Pad"); box.Length = box.Width = box.Height = 10
fil = b.newObject("PartDesign::Fillet", "Fillet"); d.recompute()
fil.Base = (box, ["Edge1"]); fil.Radius = 1; d.recompute()
print("before: body group", [o.Name for o in b.Group], "tip", b.Tip.Name)
err = None
try:
    c = BOPFeatures.BOPFeatures(d).make_multi_common(["Pad", "Cube"]); d.recompute()
    print("common", c.Name, "parent", c.getParent().Name if c.getParent() else None, "valid", c.isValid())
except Exception as e:
    err = e; print("exception:", type(e).__name__, e)
print("after: body group", [o.Name for o in b.Group], "tip", b.Tip.Name if b.Tip else None, "fillet", fil.getStatusString())
if box not in b.Group: print("REPRODUCED: Pad was removed from its Body by the Part boolean" + (" (and it raised: %s)" % err if err else ""))
elif err: print("REPRODUCED (variant): Pad stays in Body but the command fails:", err)
else: print("NOT_REPRODUCED: Pad stays in Body and Common is created")
