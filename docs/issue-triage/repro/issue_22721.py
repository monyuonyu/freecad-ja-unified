# Issue 22721: PartDesign Boolean Cut of a revolved body with a (Fasteners) screw solid fails
# ("multiple solids") and moves the body, while Part Cut works.
import FreeCAD as App, Part, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "22721", "cut_fails.FCStd")
d = App.openDocument(F); d.recompute()
body = d.getObject("Body001"); tool = d.getObject("ScrewDie")   # tool's shape is restored from the file (no Fasteners addon needed)
print("tool", tool.TypeId, "parent", tool.getParent(), "tool placement", tool.Placement, "solids", len(tool.Shape.Solids))
ref = body.Shape.cut(tool.Shape)
print("Part-level cut: solids", len(ref.Solids), "vol %.1f" % ref.Volume)
pc = d.addObject("Part::Cut", "PartCut"); pc.Base = body; pc.Tool = tool; d.recompute()
print("Part::Cut feature: solids", len(pc.Shape.Solids), "vol %.1f" % pc.Shape.Volume, pc.getStatusString())
b0 = body.Shape.BoundBox
boo = body.newObject("PartDesign::Boolean", "Boolean"); boo.Type = "Cut"; boo.addObjects([tool]); d.recompute()
print("PD Boolean: status", repr(boo.getStatusString()), "solids", len(boo.Shape.Solids), "vol %.1f" % boo.Shape.Volume)
print("tool parent after:", tool.getParent().Name if tool.getParent() else None, "tool placement after", tool.Placement)
bb = boo.Shape.BoundBox if not boo.Shape.isNull() else None
ok = boo.isValid() and len(boo.Shape.Solids) == 1 and abs(boo.Shape.Volume - ref.Volume) < 1e-3 * ref.Volume
if not ok: print("REPRODUCED: PD Boolean cut differs from Part cut (Part: %.1f, PD: %s)" % (ref.Volume, boo.getStatusString()))
else: print("NOT_REPRODUCED: PD Boolean cut gives the same single solid as Part cut")
