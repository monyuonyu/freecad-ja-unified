# Issue 16503: toggling the visibility of a Body that is linked by an App::Link makes the Link's own
# Visibility property flip briefly (false then true). Watch Link.Visibility changes with a document observer
# while toggling the Body's visibility through the GUI (ViewObject and Std_ToggleVisibility = Space key); App and Gui observers.
import FreeCAD as App, FreeCADGui as Gui, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)  # the GUI redirects print() to the report view
doc = App.newDocument("t16503")
body = doc.addObject("PartDesign::Body", "Body")
box = body.newObject("PartDesign::AdditiveBox", "Box")
doc.recompute()
link = doc.addObject("App::Link", "Link")
link.LinkedObject = body
doc.recompute()
Gui.updateGui()
log = []
class Obs:
    def slotChangedObject(self, obj, prop):
        if obj is link and prop == "Visibility":
            log.append(obj.Visibility)
class GObs:
    def slotChangedObject(self, vp, prop):
        if vp.Object is link and prop == "Visibility":
            log.append(("vp", vp.Visibility))
o = Obs(); App.addDocumentObserver(o)
g = GObs(); Gui.addDocumentObserver(g)
for i in range(2):  # 1) property, as Python
    body.ViewObject.Visibility = not body.ViewObject.Visibility
    Gui.updateGui()
for i in range(2):  # 2) Std_ToggleVisibility on the selected Body (the Space key)
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(body)
    Gui.runCommand("Std_ToggleVisibility", 0)
    Gui.updateGui()
App.removeDocumentObserver(o); Gui.removeDocumentObserver(g)
P("link Visibility changes during 4 Body toggles (2 by property, 2 by Std_ToggleVisibility):", log, "final", link.Visibility)
P("REPRODUCED (Link Visibility toggled while only the Body changed)" if log else "NOT_REPRODUCED (Link Visibility not touched)")
App.closeDocument(doc.Name)
os._exit(0)
