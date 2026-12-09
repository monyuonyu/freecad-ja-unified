# Issue 29209: an App::Link with ScaleVector (-1,1,1) (a mirror) exported to STEP comes back in the
# wrong place/orientation. Opens the reporter's testmirror.FCStd, exports Body + Link with Import.export,
# reads the STEP back and compares the bounding boxes of the solids with those of the originals.
import FreeCAD as App, os, sys, tempfile
import Import, Part
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "29209", "testmirror.FCStd"))
doc.recompute()
body, link = doc.getObject("Body"), doc.getObject("Link")
P("Link scale", link.ScaleVector, "placement", link.Placement)
def bb(b):
    return tuple(round(v, 3) for v in (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax))
want = sorted([bb(body.Shape.BoundBox), bb(link.Shape.BoundBox)])
P("original", want)
out = os.path.join(tempfile.mkdtemp(), "m.step")
Import.export([body, link], out)
d2 = App.newDocument("back")
Import.insert(out, d2.Name)
d2.recompute()
got = []
for o in d2.Objects:
    if hasattr(o, "Shape") and o.Shape.Solids and o.TypeId == "Part::Feature":
        got.append(bb(o.Shape.BoundBox))
# also the whole compound read straight
whole = Part.read(out)
got2 = sorted(bb(s.BoundBox) for s in whole.Solids)
P("reimported (Part.read)", got2)
P("reimported (Import.insert features)", sorted(got))
ok = got2 == want
P("NOT_REPRODUCED solids come back where they were" if ok else "REPRODUCED reimported solids differ from the originals")
