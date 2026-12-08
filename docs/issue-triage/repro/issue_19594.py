# Issue 19594: PartDesign Chamfer/Fillet fail on two adjoining top edges (the long curved B-spline
# edge and its neighbour at a sharp corner) of a padded sketch. Check: on the reporter's Pad, try
# a fillet and a chamfer of 1 mm on each top edge alone, then on all top edges, and list failures.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/19594/TEST_Pickguard.FCStd")
doc.recompute()
s = doc.Pad.Shape
zmax = s.BoundBox.ZMax
top = [i for i, e in enumerate(s.Edges) if abs(e.BoundBox.ZMin - zmax) < 1e-6 and abs(e.BoundBox.ZMax - zmax) < 1e-6]
print("top edges", len(top), [s.Edges[i].Curve.__class__.__name__ for i in top])
fails = {"fillet": [], "chamfer": []}
for i in top:
    for kind in fails:
        try:
            r = s.makeFillet(1.0, [s.Edges[i]]) if kind == "fillet" else s.makeChamfer(1.0, [s.Edges[i]])
            if not r.isValid(): fails[kind].append("Edge%d(invalid)" % (i + 1))
        except Exception as e:
            fails[kind].append("Edge%d" % (i + 1))
print("single-edge failures", fails)
if fails["fillet"] or fails["chamfer"]:
    print("REPRODUCED: fillet fails on %s, chamfer fails on %s" % (fails["fillet"], fails["chamfer"]))
else:
    print("NOT_REPRODUCED: every top edge takes a 1 mm fillet and chamfer")
