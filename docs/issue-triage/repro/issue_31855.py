# Issue 31855: a chain of Slider joints between linked panels collapses onto the grounded panel's
# position (all Y become -85) the first time the assembly is solved after opening the file.
# Opens the reporter's Assembly_repro.FCStd, records the panels' Y, then activates the assembly and
# recomputes it (the reporter's second trigger) and compares.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
d = os.path.join(os.environ["TRIAGE_DL"], "31855", "standalone_repro")
doc = App.openDocument(os.path.join(d, "Assembly_repro.FCStd"))
App.setActiveDocument(doc.Name)
asm = doc.getObject("CNC_M1_009_A_Y_Abstreifer")
panels = [o for o in doc.Objects if "Panel" in o.Name and o.TypeId == "App::Link"]
before = [round(p.Placement.Base.y, 3) for p in panels]
P("before", before)
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.updateGui()
    Gui.ActiveDocument.ActiveView.setActiveObject("Assembly", asm)
asm.recompute(True)
if App.GuiUp:
    Gui.updateGui()
after = [round(p.Placement.Base.y, 3) for p in panels]
P("after ", after)
collapsed = len(set(after)) < len(set(before))
P(("REPRODUCED (Y collapsed: %d distinct before, %d after)" if collapsed else "NOT_REPRODUCED (%d distinct Y before, %d after)") % (len(set(before)), len(set(after))))
if App.GuiUp:
    os._exit(0)
