# Issue 27647: ArchView (section plan) in Solid render mode drops solids that do not cross the cut plane
# (Cube001/Equipment below the cut), while Wireframe shows them.
# Needs the GUI (Solid mode reads ViewObject colours): run with run_gui.sh.
# Compare the SVG with and without those objects in each mode.
import FreeCAD as App, sys
if App.GuiUp:
    sys.stdout = open('/tmp/issue_27647.log', 'w')
import ArchSectionPlane
F = os.environ.get("TRIAGE_PILOT", ".") + "/files01/27647/doc.FCStd"
def svg(mode, drop):
    doc = App.openDocument(F)
    for n in drop:
        doc.removeObject(n)
    doc.recompute()
    sec = doc.Section
    if hasattr(sec, "Proxy") and hasattr(sec.Proxy, "svgcache"):
        sec.Proxy.svgcache = None
    s = ArchSectionPlane.getSVG(sec, renderMode=mode)
    App.closeDocument(doc.Name)
    return s or ""
res = {}
for mode in ("Wireframe", "Solid"):
    full = svg(mode, [])
    less = svg(mode, ["Equipment", "Box001", "Box"])
    res[mode] = full != less
    print(mode, "len full", len(full), "without boxes", len(less), "-> boxes drawn:", res[mode])
if res["Wireframe"] and not res["Solid"]:
    print("REPRODUCED: boxes drawn in Wireframe but not in Solid")
elif res["Solid"]:
    print("NOT_REPRODUCED: Solid mode draws the boxes too")
else:
    print("NOT_REPRODUCED(?): boxes not drawn in either mode - repro may be wrong")
import sys, os
sys.stdout.flush()
if App.GuiUp:
    os._exit(0)
