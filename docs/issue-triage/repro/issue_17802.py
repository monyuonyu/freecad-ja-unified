# Issue 17802: Pocket (Symmetric, Through all) from Sketch003 fails with "Removing splitter failed" when Refine is on.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/17802/berry-picker.FCStd")
doc.recompute()
body = doc.getObject("Body"); sk = doc.getObject("Sketch003")
print("body tip", body.Tip.Name, "valid", body.Shape.isValid(), "vol", round(body.Shape.Volume, 2))
res = {}; base_vol = body.Shape.Volume
for refine in (True, False):
    p = body.newObject("PartDesign::Pocket", "PocketR%d" % refine)
    p.Profile = sk; p.Type = "ThroughAll"; p.SideType = "Symmetric"; p.Refine = refine
    try:
        doc.recompute()
    except Exception as e:
        print("recompute raised", e)
    st = p.State
    vol = p.Shape.Volume if not p.Shape.isNull() else None
    print("refine", refine, "state", st, "valid", (not p.Shape.isNull()) and p.Shape.isValid(), "volume", vol)
    res[refine] = ("Invalid" not in st and vol is not None and vol < base_vol - 1.0)
    body.removeObject(p); doc.removeObject(p.Name); doc.recompute()
print("REPRODUCED (pocket with refine fails)" if not res[True] else "NOT_REPRODUCED (pocket with Refine=True computes)")
