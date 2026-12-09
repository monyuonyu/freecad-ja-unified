# Issue 11011 (GUI, xvfb): PartDesign_Clone of a coloured Body keeps the colour, but a clone of that
# clone falls back to the default colour, because the command copies the visuals only to the Clone
# feature inside the new Body and not to the new Body itself.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
def out(*a):
    os.write(1, (" ".join(map(str, a)) + "\n").encode())
RED = (1.0, 0.0, 0.0)
def color(obj):
    return tuple(round(c, 3) for c in obj.ViewObject.ShapeAppearance[0].DiffuseColor[:3])
def clone(doc, obj):
    before = set(o.Name for o in doc.Objects)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(doc.Name, obj.Name)
    Gui.runCommand("PartDesign_Clone"); Gui.updateGui()
    new = [doc.getObject(n) for n in set(o.Name for o in doc.Objects) - before]
    return [o for o in new if o.TypeId == "PartDesign::Body"][0]
def run():
    try:
        import Part
        doc = App.newDocument("R11011")
        body = doc.addObject("PartDesign::Body", "Body")
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        pts = [App.Vector(0,0,0), App.Vector(10,0,0), App.Vector(10,10,0), App.Vector(0,10,0)]
        for i in range(4):
            sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1) % 4]))
        pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5
        doc.recompute(); Gui.updateGui()
        mat = body.ViewObject.ShapeAppearance[0]; mat.DiffuseColor = RED
        body.ViewObject.ShapeAppearance = [mat]
        b1 = clone(doc, body); doc.recompute()
        b2 = clone(doc, b1); doc.recompute(); Gui.updateGui()
        out("Body", color(body), "clone body", color(b1), "clone of clone body", color(b2))
        out("REPRODUCED" if color(b2) != RED else "NOT_REPRODUCED")
    except Exception:
        import traceback; out("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
