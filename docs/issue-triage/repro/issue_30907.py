# Issue 30907: padding an edge of an elliptic AdditivePipe body (AfterBreak.FCStd, last feature Pad)
# yields empty or broken geometry. Opens the reporter's file, recomputes, and checks that the Pad is a
# valid single solid at least as large as the previous feature (Pocket).
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30907", "AfterBreak.FCStd"))
doc.recompute()
for n in ("AdditivePipe", "Pocket", "Pad"):
    o = doc.getObject(n); s = o.Shape
    P(n, o.State, "valid", s.isValid(), "solids", len(s.Solids), "vol %.3f" % s.Volume)
pk, pad = doc.getObject("Pocket").Shape, doc.getObject("Pad").Shape
bad = (not pad.isValid()) or len(pad.Solids) != 1 or pad.Volume < pk.Volume - 1e-6 or (not pk.isValid())
P("REPRODUCED (pocket valid %s, pad valid %s solids %d vol %.3f < %.3f?)" % (pk.isValid(), pad.isValid(), len(pad.Solids), pad.Volume, pk.Volume) if bad else "NOT_REPRODUCED (pad valid, one solid, vol %.3f >= pocket %.3f)" % (pad.Volume, pk.Volume))
