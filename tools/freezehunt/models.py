# 固まり探し用の合成モデルを作る（FreeCADCmd で実行）。
#   freecadcmd models.py -- <kind> <size S|M|L> <out.FCStd>
# 実在の図面は使わない。乱数は固定なので毎回同じものができる。
import math
import random
import sys

import FreeCAD as App
import Part

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-3:]
KIND, SIZE, OUT = args[0], args[1], args[2]
N = {
    "boxes": {"S": 50, "M": 200, "L": 800},
    "overlap": {"S": 15, "M": 40, "L": 100},
    "param": {"S": 15, "M": 60, "L": 200},
    "body": {"S": 15, "M": 50, "L": 150},
    "links": {"S": 50, "M": 300, "L": 1500},
    "nested": {"S": 40, "M": 250, "L": 1000},
    "mesh": {"S": 60, "M": 200, "L": 500},
    "bigface": {"S": 100, "M": 400, "L": 1500},
    "sketch": {"S": 40, "M": 150, "L": 500},
    "step": {"S": 50, "M": 200, "L": 800},
    "gui": {"S": 4, "M": 12, "L": 40},
}[KIND][SIZE]
rnd = random.Random(1234)
V = App.Vector


def detailed_box(w=20, d=14, h=8, holes=2):
    s = Part.makeBox(w, d, h)
    s = s.makeFillet(1.0, s.Edges)
    for k in range(holes):
        c = Part.makeCylinder(1.5, h + 2, V(4 + k * (w - 8) / max(holes - 1, 1), d / 2, -1))
        s = s.cut(c)
    return s


doc = App.newDocument("model")

if KIND in ("boxes", "step"):
    side = int(math.ceil(math.sqrt(N)))
    base = detailed_box()
    for i in range(N):
        o = doc.addObject("Part::Feature", "P%d" % i)
        o.Shape = base.copy()
        o.Placement.Base = V((i % side) * 30, (i // side) * 24, 0)
elif KIND == "overlap":
    base = detailed_box()
    for i in range(N):
        o = doc.addObject("Part::Feature", "O%d" % i)
        o.Shape = base.copy()
        o.Placement.Base = V(i * 12 + rnd.uniform(0, 2), rnd.uniform(0, 3), rnd.uniform(0, 3))
elif KIND == "param":
    side = int(math.ceil(math.sqrt(N)))
    for i in range(N):
        b = doc.addObject("Part::Box", "B%d" % i)
        b.Length, b.Width, b.Height = 20, 14, 8
        f = doc.addObject("Part::Fillet", "F%d" % i)
        f.Base = b
        f.Edges = [(e, 1.0, 1.0) for e in range(1, 13)]
        c = doc.addObject("Part::Cylinder", "C%d" % i)
        c.Radius, c.Height = 2, 12
        c.Placement.Base = V(10, 7, -2)
        cut = doc.addObject("Part::Cut", "Cut%d" % i)
        cut.Base, cut.Tool = f, c
        cut.Placement.Base = V((i % side) * 30, (i // side) * 24, 0)
elif KIND == "body":
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Base")
    box.Length, box.Width, box.Height = 10 * N + 20, 60, 20
    for i in range(N):
        cyl = body.newObject("PartDesign::SubtractiveCylinder", "Hole%d" % i)
        cyl.Radius, cyl.Height = 2.5 + (i % 3), 30
        cyl.Placement.Base = V(10 + i * 10, 15 + 30 * (i % 2), -5)
elif KIND == "links":
    src = doc.addObject("Part::Feature", "Source")
    src.Shape = detailed_box(40, 30, 10, holes=12)
    side = int(math.ceil(math.sqrt(N)))
    for i in range(N):
        lk = doc.addObject("App::Link", "L%d" % i)
        lk.LinkedObject = src
        lk.Placement.Base = V((i % side) * 50, (i // side) * 40, 0)
elif KIND == "nested":
    base = detailed_box()
    made = [0]

    def grow(parent, depth):
        for k in range(4):
            if made[0] >= N:
                return
            if depth < 3:
                p = doc.addObject("App::Part", "Asm%d_%d" % (depth, made[0]))
                p.Placement.Base = V(k * 5, 0, depth * 3)
                parent.addObject(p) if parent else None
                grow(p, depth + 1)
            else:
                o = doc.addObject("Part::Feature", "Leaf%d" % made[0])
                o.Shape = base.copy()
                o.Placement.Base = V((made[0] % 40) * 26, (made[0] // 40) * 20, 0)
                parent.addObject(o)
                made[0] += 1

    while made[0] < N:
        grow(None, 0)
elif KIND == "mesh":
    import Mesh
    m = Mesh.createSphere(50, N)
    for i in range(4):
        o = doc.addObject("Mesh::Feature", "Sphere%d" % i)
        o.Mesh = m
        o.Placement.Base = V(i * 120, 0, 0)
elif KIND == "bigface":
    side = int(math.ceil(math.sqrt(N)))
    plate = Part.makeBox(side * 6 + 6, side * 6 + 6, 10)
    cyl = [Part.makeCylinder(1.8, 14, V(4 + (i % side) * 6, 4 + (i // side) * 6, -2)) for i in range(N)]
    o = doc.addObject("Part::Feature", "Plate")
    o.Shape = plate.cut(Part.makeCompound(cyl))
elif KIND == "sketch":
    import Sketcher
    sk = doc.addObject("Sketcher::SketchObject", "Sketch")
    pts = []
    for i in range(N):
        a = 2 * math.pi * i / N
        r = 100 + (8 if i % 2 else 0)
        pts.append(V(r * math.cos(a), r * math.sin(a), 0))
    for i in range(N):
        sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % N]), False)
    cons = []
    for i in range(N):
        cons.append(Sketcher.Constraint("Coincident", i, 2, (i + 1) % N, 1))
    for i in range(0, N, 2):
        cons.append(Sketcher.Constraint("Equal", i, (i + 2) % N))
    sk.addConstraint(cons)
    pad = doc.addObject("Part::Extrusion", "Extrude")
    pad.Base = sk
    pad.Dir = V(0, 0, 10)
    pad.Solid = True

elif KIND == "gui":
    # a little of everything the buttons act on: solids, a sketch, a body with features,
    # a mesh, a link, a group (the GUI sweep presses every button against this)
    import Mesh
    import Sketcher
    grp = doc.addObject("App::DocumentObjectGroup", "Group")
    for i in range(N):
        b = doc.addObject("Part::Box", "Box%d" % i)
        b.Placement.Base = V(i * 30, 0, 0)
        grp.addObject(b)
    c = doc.addObject("Part::Cylinder", "Cylinder")
    c.Radius, c.Height = 5, 20
    c.Placement.Base = V(0, 40, 0)
    body = doc.addObject("PartDesign::Body", "Body")
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sq = [V(0, 0, 0), V(20, 0, 0), V(20, 20, 0), V(0, 20, 0)]
    for k in range(4):
        sk.addGeometry(Part.LineSegment(sq[k], sq[(k + 1) % 4]), False)
    sk.addConstraint([Sketcher.Constraint("Coincident", k, 2, (k + 1) % 4, 1) for k in range(4)])
    pad = body.newObject("PartDesign::Pad", "Pad")
    pad.Profile = sk
    pad.Length = 10
    body.Placement.Base = V(0, 80, 0)
    m = doc.addObject("Mesh::Feature", "Mesh")
    m.Mesh = Mesh.Mesh(Part.makeSphere(8).tessellate(0.2))
    m.Placement.Base = V(60, 40, 0)
    ln = doc.addObject("App::Link", "Link")
    ln.LinkedObject = c
    ln.Placement.Base = V(30, 40, 0)
    # a drawing page with a view, for the TechDraw buttons that act on a page
    page = doc.addObject("TechDraw::DrawPage", "Page")
    tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    tpl.Template = App.getResourceDir() + "Mod/TechDraw/Templates/ISO/A4_Landscape_ISO5457_minimal.svg"
    page.Template = tpl
    view = doc.addObject("TechDraw::DrawViewPart", "View")
    page.addView(view)
    view.Source = [doc.getObject("Box0")]

doc.recompute()
if KIND == "step":
    import Import
    Import.export(doc.Objects, OUT)
else:
    doc.saveAs(OUT)
print("MODEL OK %s %s %d objects -> %s" % (KIND, SIZE, len(doc.Objects), OUT))
