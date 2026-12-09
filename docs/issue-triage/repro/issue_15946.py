# Issue 15946: PartDesign AdditivePipe fails when the path (Spine) is an App::Link to the path sketch
# (made with "Replace with link"), while the same pipe on the sketch itself works.
# Uses the attached linked_bug.FCStd (s_mask = profile, s_wire = path, s_wire_linked001 = App::Link).
import FreeCAD, os, glob
d = FreeCAD.openDocument(glob.glob(os.environ["TRIAGE_DL"] + "/15946/*.FCStd")[0])
body = d.getObject("Body")
mask, wire, link = d.getObject("Sketch"), d.getObject("Sketch001"), d.getObject("Link")
d.recompute()
res = {}
for name, spine in (("sketch", (wire, [])), ("link", (link, [])),
                    ("link+edges", (link, ["Edge%d" % (i + 1) for i in range(len(wire.Shape.Edges))]))):
    p = body.newObject("PartDesign::AdditivePipe", "Pipe_" + name.replace("+", "_"))
    p.Profile = mask
    p.Spine = spine
    d.recompute()
    ok = "Invalid" not in p.State and not p.Shape.isNull() and p.Shape.Volume > 1e-6
    res[name] = ok
    print(name, p.State, "volume", (p.Shape.Volume if not p.Shape.isNull() else None))
    body.removeObject(p); d.removeObject(p.Name); d.recompute()
if res["sketch"] and not (res["link"] or res["link+edges"]):
    print("REPRODUCED: pipe works on the sketch but fails when the path is an App::Link to it")
elif res["sketch"]:
    print("NOT_REPRODUCED: pipe works with the linked path too", res)
else:
    print("NOT_REPRODUCED: pipe fails even on the sketch itself (setup problem)", res)
