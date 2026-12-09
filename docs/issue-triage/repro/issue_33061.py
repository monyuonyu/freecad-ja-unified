# Issue 33061: Part MultiFuse of a Box with a Draft Array of a Part Scale of a Cylinder drops the Box (and with small
# changes parts of the array). Checks the attached file as is, plus the reporter's two variations (Box height 199,
# Box z -101), against the volume from a fuse of the same solids done directly with TopoShape.fuse.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, flush=True)
import Draft  # the Array is a Draft array (Part::FeaturePython)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33061", "Fusion-bug.FCStd"))
box, arr, fus = doc.Box, doc.Array, doc.Fusion
bad = []
def check(tag):
    doc.recompute()
    a = arr.Shape.copy(); b = box.Shape.copy()
    ref = b.fuse(a)
    try:
        ref = ref.removeSplitter()
    except Exception:
        pass
    s = fus.Shape
    P(tag, "fusion valid", s.isValid(), "solids", len(s.Solids), "vol %.0f" % s.Volume,
      "| box %.0f array %.0f direct fuse %.0f (solids %d)" % (b.Volume, a.Volume, ref.Volume, len(ref.Solids)),
      "| state", fus.State)
    if abs(s.Volume - ref.Volume) > 1e-4 * ref.Volume or s.Volume < max(a.Volume, b.Volume) - 1:
        bad.append(tag)
check("as uploaded")
box.Height = 199
check("box height 199")
box.Height = 200
box.Placement.Base.z = -101
check("box z -101")
P(("REPRODUCED (Fusion volume wrong in: " + ", ".join(bad) + ")") if bad else "NOT_REPRODUCED (Fusion matches a direct fuse in all three cases)")
