# Issue 24630: SubShapeBinder of a sketch has zero-length / too-small edges (sketch has 8 edges).
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/24630/binder.edge.too.small.problem.FCStd")
doc.recompute()
for o in doc.Objects:
    if o.TypeId in ("Sketcher::SketchObject", "PartDesign::SubShapeBinder"):
        s = o.Shape
        lens = sorted(round(e.Length, 6) for e in s.Edges)
        print(o.Name, o.TypeId, "edges=%d wires=%d faces=%d" % (len(s.Edges), len(s.Wires), len(s.Faces)), "shortest:", lens[:3])
        if o.TypeId == "PartDesign::SubShapeBinder":
            print("  Support:", o.Support, "Offset:", getattr(o, "Offset", None), "MakeFace:", getattr(o, "MakeFace", None), "Refine:", getattr(o,"Refine",None))
            print("  check:", end=" ")
            try:
                s.check(True); print("ok")
            except Exception as e:
                print(str(e).strip().replace("\n", " | ")[:400])
b = [o for o in doc.Objects if o.TypeId == "PartDesign::SubShapeBinder"][0]
small = [e for e in b.Shape.Edges if e.Length < 1e-6]
sk = b.Support[0][0]
print("binder edges", len(b.Shape.Edges), "vs sketch edges", len(sk.Shape.Edges))
if small or len(b.Shape.Edges) != len(sk.Shape.Edges):
    print("REPRODUCED: binder has %d tiny edges" % len(small))
else:
    print("NOT_REPRODUCED")
