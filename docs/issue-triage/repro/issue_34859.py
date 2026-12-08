# Issue 34859: after delete + save + reopen, the next new object gets the ID of the deleted one,
# so its faces get the same mapped element names (;:H<id>) as the deleted feature's faces had.
# Check: the reporter's script; REPRODUCED if PocketB gets PocketA's ID or a mapped name now
# points to a different face.
# FreeCAD 26.3: an object created after delete + save + reopen gets the ID of the deleted object,
# and its faces get exactly the mapped names the deleted feature's faces had.
# Paste into the Python console (or run with freecadcmd).
import os, tempfile
import FreeCAD as App
import Part, Sketcher

path = os.path.join(tempfile.gettempdir(), "id_reuse.FCStd")
doc = App.newDocument("id_reuse")
body = doc.addObject("PartDesign::Body", "Body")
xy = body.Origin.OriginFeatures[3]


def rect_sketch(name, x0, y0, x1, y1, z):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = (xy, [""])
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(App.Vector(0, 0, z), App.Rotation())
    p = [App.Vector(x0, y0, 0), App.Vector(x1, y0, 0), App.Vector(x1, y1, 0), App.Vector(x0, y1, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]), False)
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
    return sk


def pocket(name, x0, x1):
    sk = rect_sketch(name + "Sketch", x0, 5, x1, 15, 10)
    pk = body.newObject("PartDesign::Pocket", name)
    pk.Profile = sk
    pk.Length = 3
    pk.Refine = False
    App.ActiveDocument.recompute()
    return sk, pk


def face_names():
    sh = body.Shape
    return {sh.getElementMappedName("Face%d" % i): sh.Faces[i - 1].CenterOfMass for i in range(1, len(sh.Faces) + 1)}


pad = body.newObject("PartDesign::Pad", "Pad")
pad.Profile = rect_sketch("Sketch", 0, 0, 40, 20, 0)
pad.Length = 10
pad.Refine = False
doc.recompute()

skA, pkA = pocket("PocketA", 5, 15)                 # a pocket at x = 5..15
print("PocketA ID", pkA.ID)
pkA_id = pkA.ID
before = face_names()

doc.removeObject(pkA.Name)                          # delete it, save, close, open
doc.removeObject(skA.Name)
doc.recompute()
doc.saveAs(path)
App.closeDocument(doc.Name)
doc = App.openDocument(path)
body = doc.getObject("Body")
xy = body.Origin.OriginFeatures[3]

skB, pkB = pocket("PocketB", 25, 35)                # a DIFFERENT pocket at x = 25..35
print("PocketB ID", pkB.ID)
after = face_names()
clash = []
for name, c in after.items():
    if name in before and (before[name] - c).Length > 1e-6:
        b = before[name]
        clash.append(name)
        print("  same mapped name, different face: %s  was at (%.1f, %.1f, %.1f), now at (%.1f, %.1f, %.1f)" % (name, b.x, b.y, b.z, c.x, c.y, c.z))

same_id = pkB.ID == pkA_id
print("PocketA ID", pkA_id, "PocketB ID", pkB.ID, "same:", same_id, "names now on a different face:", len(clash))
if same_id or clash:
    print("REPRODUCED (object ID reused after delete+save+reopen; %d mapped names moved to another face)" % len(clash))
else:
    print("NOT_REPRODUCED (new object got a new ID and no mapped name moved)")
