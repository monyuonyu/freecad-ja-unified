# Issue 25133: TechDraw "Lock/unlock view" (TechDraw_ExtensionLockUnlockView) does nothing
# for Draft / BIM views. Run in the GUI (xvfb). Compare a DrawViewPart with a DrawViewDraft.
import FreeCAD as App, FreeCADGui as Gui
OUT = os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/tmp/out_25133.txt"
out = open(OUT, "w")
def p(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
try:
    import Part, Draft
    Gui.activateWorkbench("TechDrawWorkbench")
    doc = App.newDocument("t")
    box = doc.addObject("Part::Box", "Box")
    circ = Draft.make_circle(10)
    page = doc.addObject("TechDraw::DrawPage", "Page")
    tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    import os
    tpl.Template = os.path.join(App.getResourceDir(), "Mod/TechDraw/Templates/ISO/A4_Landscape_blank.svg")
    page.Template = tpl
    vp = doc.addObject("TechDraw::DrawViewPart", "View"); vp.Source = [box]; page.addView(vp)
    vd = doc.addObject("TechDraw::DrawViewDraft", "DraftView"); vd.Source = circ; page.addView(vd)
    doc.recompute(); Gui.updateGui()
    res = {}
    for v in (vp, vd):
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(doc.Name, v.Name)
        before = v.LockPosition
        Gui.runCommand("TechDraw_ExtensionLockUnlockView", 0)
        Gui.updateGui()
        res[v.TypeId] = (before, v.LockPosition)
        p(v.TypeId, "LockPosition before", before, "after", v.LockPosition)
    if res["TechDraw::DrawViewPart"][0] != res["TechDraw::DrawViewPart"][1] and res["TechDraw::DrawViewDraft"][0] == res["TechDraw::DrawViewDraft"][1]:
        p("REPRODUCED: command toggles DrawViewPart but not DrawViewDraft")
    elif res["TechDraw::DrawViewDraft"][0] != res["TechDraw::DrawViewDraft"][1]:
        p("NOT_REPRODUCED: DrawViewDraft is toggled")
    else:
        p("UNCLEAR: command did not toggle either view (command may not have run)")
except Exception:
    import traceback; p(traceback.format_exc())
out.close()
for d in list(App.listDocuments()):
    App.closeDocument(d)
Gui.getMainWindow().close()
print(open(OUT).read())
