# Issue 26497: TechDraw view of an App::Part holding a Body and a Part::Mirroring of it
# shows only the mirrored copy. Check what Part.getShape() returns for the App::Part and
# what a TechDraw view of it actually projects (front view: X/Z only, so use a Top view
# where the two copies are separated in Y).
import FreeCAD as App, Part, TechDraw
F = os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/26497/x_212-017-000-01.Ag.Spr.BrkAwy.Adt.Brk.-.Copy/212-017-000-01 Ag Spr BrkAwy Adt Brk - Copy.FCStd"
d = App.openDocument(F)
p = d.Part001
s = Part.getShape(p)
print("Part.getShape(Part001): %d solids" % len(s.Solids))
has_orig = any(so.BoundBox.YMin > 0 for so in s.Solids)
has_mirr = any(so.BoundBox.YMax < 0 for so in s.Solids)
print("contains original body (Y>0):", has_orig, " mirrored (Y<0):", has_mirr)
page = d.addObject("TechDraw::DrawPage", "Page")
tpl = d.addObject("TechDraw::DrawSVGTemplate", "Template")
import os
tdir = os.path.join(App.getResourceDir(), "Mod/TechDraw/Templates")
cands = [f for f in sorted(os.listdir(tdir)) if f.endswith(".svg")] if os.path.isdir(tdir) else []
if cands:
    tpl.Template = os.path.join(tdir, cands[0])
page.Template = tpl
v = d.addObject("TechDraw::DrawViewPart", "View")
page.addView(v)
v.Source = [p]
v.Direction = App.Vector(0, 0, 1)   # top view: copies separated in Y
d.recompute()
v.recompute()
import time
for i in range(50):
    if v.getVisibleEdges(): break
    time.sleep(0.2)
edges = v.getVisibleEdges()
ys = [vx.Point.y for e in edges for vx in e.Vertexes]
print("visible edges:", len(edges), " y range in view: %.2f .. %.2f" % (min(ys), max(ys)) if ys else "")
if not (has_orig and has_mirr):
    print("REPRODUCED: getShape drops one copy")
elif ys and min(ys) < -10 and max(ys) > 10:
    print("NOT_REPRODUCED: both the body and its mirror are in the shape and in the TechDraw view")
elif ys:
    print("REPRODUCED: TechDraw view covers only one side")
else:
    print("UNCLEAR: TechDraw view produced no edges headless")

# Synthetic case without the SheetMetal addon: App::Part { Body(Pad), Part::Mirroring(Body) }
d2 = App.newDocument("syn")
part = d2.addObject("App::Part", "Part")
body = d2.addObject("PartDesign::Body", "Body"); part.addObject(body)
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]; sk.MapMode = "FlatFace"
import Part as P
pts = [App.Vector(0,10,0), App.Vector(20,10,0), App.Vector(20,30,0), App.Vector(0,30,0)]
for i in range(4): sk.addGeometry(P.LineSegment(pts[i], pts[(i+1)%4]))
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5
m = d2.addObject("Part::Mirroring", "Mirror"); m.Source = body; m.Normal = App.Vector(0,1,0)
part.addObject(m)
body.Visibility = False  # the GUI hides the source of a mirror
d2.recompute()
s2 = Part.getShape(part)
print("synthetic: Part.getShape(Part) solids =", len(s2.Solids), "(body hidden as the GUI does after Mirror)")
if len(s2.Solids) < 2:
    print("SYNTH_REPRODUCED: hidden source body is dropped from the App::Part shape (by design: App::Part only includes visible children)")
else:
    print("SYNTH_NOT_REPRODUCED")
