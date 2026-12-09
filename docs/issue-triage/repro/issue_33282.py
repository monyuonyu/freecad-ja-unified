# Issue 33282: adding the last arc of Sketch332 to the spine of AdditivePipe032 ("ProblemAdditivePipe") makes the
# whole body disappear without an error. Recomputes the file as saved (5 spine edges), then with every sketch edge.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33282", "bodytubes.FCStd"))
doc.recompute()
pipe = doc.AdditivePipe032; body = doc.Body063; sk = doc.Sketch332
def show(tag):
    s = pipe.Shape; b = body.Shape
    print(tag, "spine", pipe.Spine[1], "| pipe state", pipe.State, "null", s.isNull(),
          "vol %.1f" % (0 if s.isNull() else s.Volume), "valid", (not s.isNull()) and s.isValid(),
          "| body null", b.isNull(), "vol %.1f" % (0 if b.isNull() else b.Volume), "| base vol %.1f" % pipe.BaseFeature.Shape.Volume, flush=True)
    return (not b.isNull()) and b.Volume > pipe.BaseFeature.Shape.Volume and "Invalid" not in pipe.State
print("sketch edges", len(sk.Shape.Edges), [e.Curve.__class__.__name__ for e in sk.Shape.Edges])
ok0 = show("as saved")
pipe.Spine = (sk, ["Edge%d" % (i + 1) for i in range(len(sk.Shape.Edges))])
doc.recompute()
ok1 = show("all edges")
silent = (not ok1) and "Invalid" not in pipe.State
print("REPRODUCED (with the last arc the body is lost%s)" % (" without an error" if silent else ", with an error state") if not ok1 else "NOT_REPRODUCED (body grows with the last arc too; as saved ok=%s)" % ok0)
