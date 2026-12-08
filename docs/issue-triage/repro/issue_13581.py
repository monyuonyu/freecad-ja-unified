# Issue 13581: an App::Part holding a PD Body and a Part Mirror (of that Body) exports to STEP with only one solid
# Runs both the App exporter (Import.export) and, under the GUI, ImportGui.export (the File > Export path).
import FreeCAD as App, Import, os, tempfile
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "13581", "mirror bug.FCStd"))
doc.recompute()
part = doc.getObject("Part")
print("Part.Group", [o.Name for o in part.Group])
for n in ("Body", "Mirror"):
    o = doc.getObject(n)
    print(n, "Visibility", o.Visibility, "solids", len(o.Shape.Solids), "vol %.1f" % o.Shape.Volume, "InList", [x.Name for x in o.InList])
exporters = [("Import", Import.export)]
if App.GuiUp:
    import FreeCADGui, ImportGui
    FreeCADGui.updateGui()
    print("GUI: Body visible", doc.getObject("Body").ViewObject.Visibility, "claimed by Mirror", [o.Name for o in doc.getObject("Mirror").ViewObject.claimChildren()])
    exporters.append(("ImportGui", ImportGui.export))
missing = []
for tag, fn in exporters:
    p = os.path.join(tempfile.mkdtemp(), "m.step")
    fn([part], p)
    d2 = App.newDocument("re" + tag)
    Import.insert(p, d2.Name)
    solids = []
    for x in d2.Objects:
        if x.isDerivedFrom("Part::Feature") and not x.Shape.isNull():
            for s in x.Shape.Solids:
                solids.append((x.Label, round(s.Volume, 1), tuple(round(c, 1) for c in s.BoundBox.Center)))
    print(tag, "solids after reimport", solids)
    uniq = set((v, c) for _, v, c in solids)
    if len(uniq) < 2:
        missing.append(tag)
print(("REPRODUCED (only one solid in the STEP written by " + ", ".join(missing) + ")") if missing else "NOT_REPRODUCED (both the body and its mirror are in the STEP from every exporter tried)")
if App.GuiUp:
    FreeCADGui.getMainWindow().close()
