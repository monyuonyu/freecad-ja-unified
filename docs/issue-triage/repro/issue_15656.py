# Issue 15656: Part::Compound of an App::Part and a Body: the App::Part contributes nothing.
import os
import FreeCAD as App, Part, glob
for f in sorted(glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/15656/*.FCStd")):
    doc = App.openDocument(f)
    comps = [o for o in doc.Objects if o.TypeId == "Part::Compound"]
    if not comps: continue
    for o in doc.Objects: o.touch()
    doc.recompute()
    for c in comps:
        print(f.split("/")[-1], c.Label, "links:", [(l.Label, l.TypeId) for l in c.Links], "solids:", len(c.Shape.Solids))
        for l in c.Links:
            s = Part.getShape(l)
            kids = [(k.Label, k.TypeId, k.Visibility) for k in getattr(l, "Group", [])][:8]
            print("   ", l.Label, l.TypeId, "Part.getShape solids:", len(s.Solids), "null:", s.isNull(), "children:", kids)
        empty = [l.Label for l in c.Links if Part.getShape(l).isNull() or not Part.getShape(l).Solids]
        print(("REPRODUCED: compound member gives empty shape: %s" % empty) if empty else "NOT_REPRODUCED")
