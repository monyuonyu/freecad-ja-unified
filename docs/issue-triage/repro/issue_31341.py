# Issue 31341: an object attached with MapMode FlatFace to a plane of an LCS nested in a Body ends up
# somewhere else than one attached with ObjectXY to the same plane (outside a Body both agree).
# Open both attached files, recompute, and compare LCS001 (FlatFace) and LCS002 (ObjectXY) placements.
import FreeCAD as App, os
d = os.path.join(os.environ["TRIAGE_DL"], "31341")
res = {}
for name in ("Demo_unnested.FCStd", "Demo_nested_in_body.FCStd"):
    doc = App.openDocument(os.path.join(d, name))
    doc.recompute()
    objs = {o.Label: o for o in doc.Objects}
    a, b = objs.get("LCS001"), objs.get("LCS002")
    for o in (a, b):
        print(name, o.Label, o.MapMode, [s[0].Label + ":" + ",".join(s[1]) for s in o.AttachmentSupport], o.Placement)
    pa, pb = a.getGlobalPlacement(), b.getGlobalPlacement()
    same = pa.isSame(pb, 1e-6)
    print(name, "same global placement:", same)
    res[name] = same
    App.closeDocument(doc.Name)
if res["Demo_unnested.FCStd"] and not res["Demo_nested_in_body.FCStd"]:
    print("REPRODUCED: FlatFace and ObjectXY disagree only for the LCS nested in the Body")
elif not res["Demo_nested_in_body.FCStd"]:
    print("REPRODUCED: FlatFace and ObjectXY disagree (also outside the Body: %s)" % (not res["Demo_unnested.FCStd"]))
else:
    print("NOT_REPRODUCED: both modes give the same placement")
