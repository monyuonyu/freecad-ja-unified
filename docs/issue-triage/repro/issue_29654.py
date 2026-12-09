# Issue 29654: SubShapeBinder Offset=1 on this shape hangs (makeOffset2D).
# Run under `timeout`; a hang means REPRODUCED (the wrapper prints that).
import sys, time, FreeCAD as App, Part
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29654/x/subshapebinder_offset_crash_test.FCStd")
b = d.getObject("Binder")
print("binder edges:", len(b.Shape.Edges), "faces:", len(b.Shape.Faces), "join", b.OffsetJoinType, flush=True)
import os
mode = os.environ.get("MODE", "pos")
t = time.time()
if mode == "raw":
    s = b.Shape.makeOffset2D(1.0, 0, False, False, False)
    print("raw makeOffset2D ok", time.time() - t, len(s.Edges), flush=True)
else:
    b.Offset = 1.0 if mode == "pos" else -1.0
    d.recompute()
    print("recompute done in %.1fs, state=%s, edges=%d" % (time.time() - t, b.State, len(b.Shape.Edges)), flush=True)
print("NOT_REPRODUCED: finished (mode %s)" % mode, flush=True)
