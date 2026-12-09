# Issue 30455: padding a ring sketch through two holed columns makes a broken surface instead of a solid
# when the pad is 6.29 mm or longer. Opens the reporter's file, recomputes, and checks the validity and
# volume of each Pad feature after Pocket.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30455", "bug_ring_pad.FCStd"))
doc.recompute()
bad = []
prev = doc.getObject("Pocket").Shape
for n in ("Pocket", "Pad002", "Pad003"):
    o = doc.getObject(n); s = o.Shape
    P(n, o.State, "len", getattr(o, "Length", ""), "valid", s.isValid(), "solids", len(s.Solids), "vol %.3f" % s.Volume)
    if n != "Pocket" and (not s.isValid() or len(s.Solids) != 1 or s.Volume < prev.Volume - 1e-6):
        bad.append(n)
    prev = s
P("REPRODUCED (%s broken)" % bad if bad else "NOT_REPRODUCED (pads valid single solids)")
