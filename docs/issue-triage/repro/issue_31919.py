# Issue 31919: a sketch that uses a feature of a Local Coordinate System (LCS) as external
# geometry is not recomputed when the LCS AttachmentOffset changes.
# Opens the reporter's file, moves the LCS by +20 mm in X through AttachmentOffset, runs a normal
# document recompute (what the GUI does) and checks whether the external point in the sketch moved.
import os, shutil, tempfile
import FreeCAD as App

src = os.path.join(os.environ["TRIAGE_DL"], "31919", "LCS.external.geom.update.FCStd")
tmp = tempfile.mkdtemp(); path = os.path.join(tmp, "t31919.FCStd"); shutil.copy(src, path)
doc = App.openDocument(path)
doc.recompute()
sk = doc.getObject("Sketch"); lcs = doc.getObject("LCS")
print("ExternalGeometry", [(o.Name, s) for o, s in sk.ExternalGeometry])
def ext_pts():
    out = []
    for g in sk.ExternalGeo:
        if hasattr(g, "X"): out.append((round(g.X, 3), round(g.Y, 3)))
    return out
before = ext_pts()
print("before: LCS", lcs.Placement.Base, "external points", before)
off = lcs.AttachmentOffset; off.Base = off.Base + App.Vector(20, 0, 0); lcs.AttachmentOffset = off
print("touched after the change: LCS", "Touched" in lcs.State, "Sketch", "Touched" in sk.State, "Sketch.OutList", [o.Name for o in sk.OutList])
doc.recompute()
after = ext_pts()
print("after doc.recompute: LCS", lcs.Placement.Base, "external points", after)
sk.touch(); doc.recompute()
forced = ext_pts()
print("after forcing the sketch:", forced)
if after == before and forced != before:
    print("REPRODUCED the sketch keeps the old external point until it is recomputed by hand")
elif after != before:
    print("NOT_REPRODUCED the sketch follows the LCS on a normal recompute")
else:
    print("NOT_REPRODUCED? the point did not move even when forced", before, forced)
shutil.rmtree(tmp, ignore_errors=True)
