# Issue 14987: with "Allow duplicate object labels" on, addObject("Part::Feature","Unfold") repeatedly still gets Unfold001, Unfold002 labels
import FreeCAD
FreeCAD.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("DuplicateLabels", True)
doc = FreeCAD.newDocument("t14987")
labels = {}
for t in ("Part::Feature", "App::FeaturePython", "Part::Box"):
    objs = [doc.addObject(t, "Unfold" + t.split("::")[1]) for _ in range(3)]
    labels[t] = [o.Label for o in objs]
    print(t, [o.Name for o in objs], labels[t])
bad = [t for t, l in labels.items() if len(set(l)) != 1]
print(("REPRODUCED (labels still get numbered for " + ", ".join(bad) + ")") if bad else "NOT_REPRODUCED (all copies keep the same label)")
