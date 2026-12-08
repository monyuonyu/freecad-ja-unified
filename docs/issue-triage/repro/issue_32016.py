# Issue 32016 (PR 33025): preselecting the bottom and top faces of ONE object and running
# PartDesign_AdditiveLoft puts both faces into Profile and leaves Sections empty, so the loft
# has nothing to loft to. Check (GUI): a 2x3x10 box feature in a Body, select its two
# horizontal faces, run the command, read Profile/Sections and the result volume (60 if right).
import os, sys
import FreeCAD as App, FreeCADGui as Gui, Part
def out(*a): os.write(1, (" ".join(str(x) for x in a) + "\n").encode())
Gui.activateWorkbench("PartDesignWorkbench")
doc = App.newDocument("L32016")
body = doc.addObject("PartDesign::Body", "Body")
Gui.activeDocument().activeView().setActiveObject("pdbody", body)
box = body.newObject("PartDesign::Feature", "Box")
box.Shape = Part.makeBox(2, 3, 10)
doc.recompute()
faces = [n for z, n in sorted((f.CenterOfMass.z, "Face%d" % (i + 1))
         for i, f in enumerate(box.Shape.Faces) if abs(f.normalAt(0, 0).z) > 0.99)]
Gui.Selection.clearSelection()
for n in faces:
    Gui.Selection.addSelection(doc.Name, box.Name, n)
try:
    Gui.runCommand("PartDesign_AdditiveLoft", 0)
    Gui.updateGui()
    doc.recompute()
except Exception as e:
    out("command raised", repr(e))
lofts = [o for o in body.Group if o.TypeId == "PartDesign::AdditiveLoft"]
if not lofts:
    out("NOT_REPRODUCED? no loft was created (cannot judge)")
else:
    loft = lofts[0]
    prof = (loft.Profile[0].Name, list(loft.Profile[1])) if loft.Profile else None
    secs = [(o.Name, list(s)) for o, s in loft.Sections]
    vol = None if loft.Shape.isNull() else round(loft.Shape.Volume, 3)
    out("faces", faces, "Profile", prof, "Sections", secs, "volume", vol)
    if len(secs) == 0:
        out("REPRODUCED (both faces went into Profile, Sections is empty)")
    else:
        out("NOT_REPRODUCED (first face is the profile, the other a section)")
try:
    if Gui.Control.activeDialog():
        Gui.Control.closeDialog()
except Exception:
    pass
sys.stdout.flush()
os._exit(0)
