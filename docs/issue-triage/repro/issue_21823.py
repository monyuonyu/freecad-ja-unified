# Issue 21823: Std_ToggleVisibility on an object selected inside a link to a Part hides the link,
# not the selected object. Run in the GUI (xvfb).
import os, sys, traceback
import FreeCAD as App, FreeCADGui as Gui
out = []
try:
    doc = App.newDocument("V21823")
    part = doc.addObject("App::Part", "Part")
    box = doc.addObject("Part::Box", "Box"); peer = doc.addObject("Part::Box", "Peer")
    part.addObject(box); part.addObject(peer)
    link = doc.addObject("App::Link", "Link"); link.LinkedObject = part
    doc.recompute(); Gui.updateGui()
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(doc.Name, link.Name, box.Name + ".")
    Gui.runCommand("Std_ToggleVisibility"); Gui.updateGui()
    out.append("after toggle: link.Visibility=%s box.Visibility=%s peer=%s" % (link.Visibility, box.Visibility, peer.Visibility))
    if not link.Visibility or box.Visibility:
        out.append("REPRODUCED: toggling the box selected inside the linked Part acted on the link, not the box")
    else:
        out.append("NOT_REPRODUCED: the box itself was hidden, the link stays visible")
except Exception:
    out.append("ERROR " + traceback.format_exc())
print("\n".join(out)); sys.stdout.flush()
open("/tmp/b30_out.txt", "w").write("\n".join(out))
os._exit(0)
