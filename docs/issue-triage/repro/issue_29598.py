# Issue 29598: PartDesign AdditivePipe "A fatal error occured when making the pipe" when sweeping a
# circle along a 180-degree arc (edge case). The reporter's last file: sweep Sketch009 along Sketch013.
# Check: add that AdditivePipe (whole sketch as spine, as the reporter did) and recompute.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/29598/adapter_AC2.FCStd")
doc.recompute()
prof, spine = doc.Sketch009, doc.Sketch013
body = [b for b in doc.findObjects("PartDesign::Body") if spine in b.Group][0]
print("body", body.Name, "spine edges", [(e.Curve.__class__.__name__, round(e.Length, 3)) for e in spine.Shape.Edges],
      "profile in body", prof in body.Group, "tip", body.Tip.Name)
pipe = body.newObject("PartDesign::AdditivePipe", "TestPipe")
pipe.Profile = prof
pipe.Spine = spine
doc.recompute()
sh = pipe.Shape
print("pipe state", pipe.State, "valid", pipe.isValid(), "solids", len(sh.Solids) if not sh.isNull() else 0)
add = pipe.AddSubShape
if pipe.isValid() and not add.isNull() and add.isValid() and add.Volume > 1e-3:
    print("NOT_REPRODUCED: pipe made, swept volume %.3f" % add.Volume)
else:
    print("REPRODUCED: pipe failed (state %s)" % pipe.State)
