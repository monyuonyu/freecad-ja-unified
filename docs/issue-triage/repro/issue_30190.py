# Issue 30190: PartDesign Pocket through two angled (round) surfaces fails when the pocket is longer
# than the part; it only works when the depth matches the cylinder.
# Check: on the reporter's file, lengthen each Pocket (x1.5, x3, Through all) and see whether it still
# removes material and gives a valid single solid.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/30190/pocket-hole-problem.FCStd")
doc.recompute()
bad = []
for name in ("Pocket", "Pocket001"):
    p = doc.getObject(name)
    base = p.BaseFeature.Shape.Volume
    L0, T0 = p.Length.Value, p.Type
    print(name, "Type", T0, "Length %.3f" % L0, "removed %.4f" % (base - p.Shape.Volume), "valid", p.isValid(), p.Shape.isValid())
    for kind, val in (("len", L0 * 1.5), ("len", L0 * 3), ("type", "ThroughAll")):
        if kind == "len":
            p.Type = "Length"; p.Length = val
        else:
            p.Type = val
        doc.recompute()
        sh = p.Shape
        removed = base - sh.Volume if not sh.isNull() else 0
        ok = p.isValid() and not sh.isNull() and sh.isValid() and len(sh.Solids) == 1 and removed > 1e-3
        print("  %s=%s -> valid %s shapeValid %s solids %d removed %.4f state %s" % (kind, val, p.isValid(), (not sh.isNull()) and sh.isValid(), len(sh.Solids), removed, p.State))
        if not ok:
            bad.append((name, kind, val))
    p.Type = T0; p.Length = L0; doc.recompute()
if bad:
    print("REPRODUCED: pocket fails for %s" % bad)
else:
    print("NOT_REPRODUCED: longer pockets cut correctly")
