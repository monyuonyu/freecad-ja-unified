# Issue 25037: PartDesign SubShapeBinder - changing Offset does not update the shape (and the sketch that uses the
# binder's edges as external geometry does not follow). Opens the reporter's file, records the binder's bounding box
# and the sketch's external edges, changes Binder.Offset, recomputes and checks both moved.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "25037", "subshape_binder_offset.FCStd"))
doc.recompute()
b = doc.getObject("Binder"); sk = doc.getObject("Sketch002")
def ext_len():
    return sum(e.Length for e in sk.Shape.Edges) if not sk.Shape.isNull() else 0.0
def ext_geo():
    n = len(sk.ExternalGeo) if hasattr(sk, "ExternalGeo") else 0
    return n, sum(g.length() for g in list(sk.ExternalGeo)[2:] if hasattr(g, "length"))
bb0 = b.Shape.BoundBox; eg0 = ext_geo()
print("offset", b.Offset, "binder bbox", bb0, "external", eg0, "states", b.State, sk.State, flush=True)
results = []
for off in (b.Offset + 3.0, 0.0):
    b.Offset = off
    doc.recompute()
    bb = b.Shape.BoundBox; eg = ext_geo()
    print("offset", off, "binder bbox", bb, "external", eg, "states", b.State, sk.State, flush=True)
    results.append((bb.XLength, eg))
binder_moved = abs(results[0][0] - bb0.XLength) > 1e-6 and abs(results[1][0] - bb0.XLength) > 1e-6
sketch_moved = abs(results[0][1][1] - eg0[1]) > 1e-6 and abs(results[1][1][1] - eg0[1]) > 1e-6
if binder_moved and sketch_moved:
    print("NOT_REPRODUCED (binder shape and the sketch's external edges follow Offset)")
else:
    print("REPRODUCED (binder follows Offset: %s, sketch external edges follow: %s)" % (binder_moved, sketch_moved))
