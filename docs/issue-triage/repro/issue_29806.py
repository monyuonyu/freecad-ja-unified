# Issue 29806: a Pad in a Body shows the mesh of an outside object.
# The Pad's sketch is attached to a face of an outside Part::Refine (mesh-derived solid, 743 faces).
# ProfileBased::getBaseObject() takes that support as an implicit base, so the Pad is fused with it.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29806/Binder.pad.mesh.FCStd")
p = d.getObject("Pad"); s = d.getObject("Sketch")
for o in d.Objects: o.touch()
d.recompute()
base = p.getParentGeoFeatureGroup()
print("sketch support:", s.AttachmentSupport[0][0].Name, s.AttachmentSupport[0][0].TypeId)
print("Pad.BaseFeature:", p.BaseFeature, " AddSubShape faces:", len(p.AddSubShape.Faces), " Pad faces:", len(p.Shape.Faces))
if len(p.Shape.Faces) > len(p.AddSubShape.Faces) + 5 and p.BaseFeature is None:
    print("REPRODUCED: Pad without BaseFeature contains the outside support solid (%d faces)" % len(p.Shape.Faces))
else:
    print("NOT_REPRODUCED")
