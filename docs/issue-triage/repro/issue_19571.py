# Issue 19571: LCS attached in 'Translate' mode to the origin point ignores AttachmentOffset rotation.
import FreeCAD as App
doc = App.newDocument("i19571")
res = {}
for mode in ("Translate", "FlatFace"):
    part = doc.addObject("App::Part", "Part")
    lcs = doc.addObject("Part::LocalCoordinateSystem", "LCS"); part.addObject(lcs)
    feats = part.Origin.OriginFeatures
    pt = [f for f in feats if f.Role == "Origin"][0] if any(getattr(f, "Role", "") == "Origin" for f in feats) else feats[-1]
    xy = [f for f in feats if getattr(f, "Role", "") == "XY_Plane"][0]
    lcs.AttachmentSupport = [(part.Origin, (pt if mode == "Translate" else xy).Name + ".")]
    lcs.MapMode = mode
    lcs.AttachmentOffset = App.Placement(App.Vector(100, 0, 0), App.Rotation(App.Vector(0, 0, 1), 90))
    doc.recompute()
    p = lcs.Placement
    res[mode] = p
    print(mode, "support", lcs.AttachmentSupport, "pos", p.Base, "angle", round(p.Rotation.Angle * 57.29578, 3))
ok = abs(res["Translate"].Rotation.Angle - res["FlatFace"].Rotation.Angle) < 1e-6
print("NOT_REPRODUCED" if ok else "REPRODUCED (Translate mode drops the AttachmentOffset rotation; FlatFace keeps it)")
