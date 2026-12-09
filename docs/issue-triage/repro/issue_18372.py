# Issue 18372: files saved with 0.21.1 get wrong/no edges for Fillet/Chamfer after recompute in 1.x
import os
import FreeCAD as App
D = os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/18372/"
bad = []
for fn in ("v0211_FilletsOK.FCStd", "v0211_ChamfersOK.FCStd"):
    d = App.openDocument(D + fn)
    before = {o.Name: (o.Shape.Volume if hasattr(o, "Shape") and not o.Shape.isNull() else None)
              for o in d.Objects if o.TypeId in ("Part::Fillet", "Part::Chamfer")}
    for o in d.Objects: o.touch()
    d.recompute()
    for o in d.Objects:
        if o.TypeId in ("Part::Fillet", "Part::Chamfer"):
            v = o.Shape.Volume if not o.Shape.isNull() else None
            st = o.State
            b = before.get(o.Name)
            print(fn, o.Name, [e[0] for e in o.Edges][:6], "vol before", b, "after", v, st, flush=True)
            if "Invalid" in st or "Error" in st or v is None or (b and abs(v - b) > 1e-3 * abs(b)):
                bad.append((fn, o.Name))
    App.closeDocument(d.Name)
if bad: print("REPRODUCED: fillet/chamfer changed or failed after recompute:", bad)
else: print("NOT_REPRODUCED: fillets/chamfers keep their volume and recompute fine")
