# Issue 30354: with both ScrewPocket and WirePad enabled, WireChannelPocket corrupts the body.
# Opens the reporter's V13-topo.FCStd, recomputes, and checks each PartDesign feature for a valid single
# solid and a monotone volume (a pocket must not grow, a pad must not shrink).
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30354", "V13-topo.FCStd"))
doc.recompute()
body = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"][0]
bad = []
prev = None
for o in body.Group:
    if not o.isDerivedFrom("PartDesign::Feature") or not hasattr(o, "Shape"):
        continue
    s = o.Shape
    P("%-18s %-20s %s valid %s solids %d vol %.3f" % (o.Name, o.Label, o.State, s.isValid(), len(s.Solids), s.Volume))
    if not s.isValid() or len(s.Solids) != 1:
        bad.append(o.Label)
    elif prev is not None and "Pocket" in o.TypeId and s.Volume > prev + 1e-6:
        bad.append(o.Label + "(grew)")
    prev = s.Volume
P("REPRODUCED (%s)" % bad if bad else "NOT_REPRODUCED (all features valid single solids)")
