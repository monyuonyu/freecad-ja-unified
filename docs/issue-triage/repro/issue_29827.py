# Issue 29827: a sketch made on a face of an outside object gets a ShapeBinder copy that sits offset.
# Checks the reporter's saved result (made by the GUI workflow): the binder copy should coincide with its source.
import os
import glob, FreeCAD as App
d = App.openDocument(glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/data/29827/x/*.FCStd")[0])
src = d.getObject("Part__Feature404"); b = d.getObject("CopyPart__Feature404")
d.recompute()
def gbb(o):
    s = o.Shape.copy(); s.Placement = o.getGlobalPlacement() if hasattr(o, "getGlobalPlacement") else o.Placement
    return s.BoundBox
sb, bb = gbb(src), gbb(b)
print("source global bbox centre:", sb.Center)
print("binder global bbox centre:", bb.Center)
print("binder Support:", b.Support, "TraceSupport:", b.TraceSupport)
off = (sb.Center - bb.Center).Length
print("offset %.3f mm" % off)
print("REPRODUCED: binder copy is offset from its source" if off > 1e-3 else "NOT_REPRODUCED")
