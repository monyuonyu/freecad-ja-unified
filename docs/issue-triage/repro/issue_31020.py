# Issue 31020: Part Cut of a Whitworth-threaded grease nipple from a bearing housing gives an invalid
# solid. Opens the reporter's LuffingDamperMiddleSupport.FCStd (with its linked files in the same folder),
# recomputes, and checks Cut003 (and every Part::Cut) for validity.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
d = os.path.join(os.environ["TRIAGE_DL"], "31020")
for f in ("LuffingConRodParams.FCStd", "0,25in Grease Nipple.FCStd", "LuffingDamperShaft.FCStd"):
    App.openDocument(os.path.join(d, f))
doc = App.openDocument(os.path.join(d, "LuffingDamperMiddleSupport.FCStd"))
for dd in App.listDocuments().values():
    dd.recompute()
bad = []
for o in doc.Objects:
    if o.TypeId == "Part::Cut":
        s = o.Shape
        v = s.isValid()
        P(o.Name, o.Label, o.State, "valid", v, "solids", len(s.Solids), "vol %.2f" % s.Volume)
        for b in (o.Base, o.Tool):
            P("   ", b.Name, b.TypeId, "valid", b.Shape.isValid(), "vol %.2f" % b.Shape.Volume)
        if not v:
            bad.append(o.Name)
P("REPRODUCED (invalid: %s)" % bad if bad else "NOT_REPRODUCED (all Part::Cut valid)")
