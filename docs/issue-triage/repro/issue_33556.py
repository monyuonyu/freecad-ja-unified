# Issue 33556: Pocket "Up to shape" (whole previous shape) leaves the cut shifted away from the sketch
# plane. Opens the reporter's file and compares where Pocket001 starts cutting (YMin of the removed
# material; the sketch lies on the face y = -8.66) for: UpToShape = the whole Pocket, UpToShape = all
# its faces listed one by one, and plain Length 8.66 (reference: should start at the sketch plane).
import os
import FreeCAD as App

doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33556", "allen.FCStd"))
pk = doc.getObject("Pocket001")
prev = doc.getObject("Pocket")
doc.recompute()
sk_y = doc.getObject("Sketch002").Placement.Base.y
def report(tag):
    s = pk.Shape
    removed = prev.Shape.cut(s)
    bb = removed.BoundBox if removed.Volume > 1e-9 else None
    print(tag, "state", pk.State, "removed volume", round(removed.Volume, 3), "removed bbox", bb)
    return bb
res = {}
res["whole"] = report("UpToShape whole shape:")
nf = len(prev.Shape.Faces)
pk.UpToShape = [(prev, ["Face%d" % i for i in range(1, nf + 1)])]
doc.recompute()
res["faces"] = report("UpToShape %d faces listed:" % nf)
pk.Type = "Length"
pk.Length = abs(sk_y)
doc.recompute()
res["length"] = report("Length %.3f:" % abs(sk_y))
print("sketch plane y =", round(sk_y, 4))
gaps = {k: round(v.YMin - sk_y, 4) for k, v in res.items() if v}
print("gap between sketch plane and start of the cut:", gaps)
if any(abs(gaps.get(k, 0)) > 1e-4 for k in ("whole", "faces")) and abs(gaps.get("length", 1)) < 1e-4:
    print("REPRODUCED up-to-shape pocket starts away from the sketch plane:", gaps)
else:
    print("NOT_REPRODUCED", gaps)
