# Issue 25071: a Part::Part2DObject (pAXIS002, Part2DObjectPython) inside a PartDesign Body.
# Re-attaching Sketch to pAXIS002 makes Pad fail ("Null shape" / "Tip shape is empty").
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/25071/Body_internals_test103a.FCStd")
for o in d.Objects: o.touch()
d.recompute()
print("before: Pad valid", d.Pad.isValid(), d.Pad.getStatusString(), "solids", len(d.Pad.Shape.Solids))
print("Group order:", [o.Name for o in d.Body.Group], " Pad.BaseFeature:", d.Pad.BaseFeature and d.Pad.BaseFeature.Name)
d.Sketch.AttachmentSupport = [(d.pAXIS002, "")]
d.recompute()
bad = [(o.Name, o.getStatusString()) for o in d.Objects if not o.isValid()]
print("after re-attach: invalid =", bad)
print("Pad.BaseFeature:", d.Pad.BaseFeature and d.Pad.BaseFeature.Name, " Pad solids:", len(d.Pad.Shape.Solids) if not d.Pad.Shape.isNull() else "null")
if bad or d.Pad.Shape.isNull():
    print("REPRODUCED: Pad fails after attaching its sketch to the Part2DObject")
else:
    print("NOT_REPRODUCED")
# Why: pAXIS002's shape carries 6 solids (arrow heads). ProfileBased::getBaseObject() takes the
# sketch's AttachmentSupport as implicit base when it is a Part::Feature, so those solids become
# the Pad's base. Show that the same shape as a plain Part::Feature support fails the same way.
s = d.pAXIS002.Shape
print("pAXIS002 shape: solids=%d faces=%d edges=%d" % (len(s.Solids), len(s.Faces), len(s.Edges)))
