# PR 33158 / PR 33152: a saved, unchanged TechDraw drawing (projection group + dimension) must stay
# unmodified (1) after it is opened, (2) after its page is shown, (3) after the page is exported to PDF.
# Prints one REPRODUCED / NOT_REPRODUCED line per step. Run in the GUI (xvfb).
import os, glob, tempfile, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore

def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()

def state(d):
    g = Gui.getDocument(d.Name)
    return g.Modified, [o.Name for o in d.Objects if "Touched" in o.State], list(d.UndoNames)

out = []
try:
    import TechDraw, TechDrawGui
    tdir = tempfile.mkdtemp(prefix="pr33158-")
    tmpl = sorted(glob.glob(os.path.join(App.getResourceDir(), "Mod", "TechDraw", "Templates", "ISO", "*A4*Landscape*.svg")))
    tmpl = tmpl[0] if tmpl else os.path.join(App.getResourceDir(), "Mod", "TechDraw", "Templates", "Default_Template_A4_Landscape.svg")
    d = App.newDocument("td33158")
    box = d.addObject("Part::Box", "Box"); box.Length = 40; box.Width = 20; box.Height = 10
    page = d.addObject("TechDraw::DrawPage", "Page")
    t = d.addObject("TechDraw::DrawSVGTemplate", "Template"); t.Template = tmpl; page.Template = t
    grp = d.addObject("TechDraw::DrawProjGroup", "ProjGroup"); page.addView(grp)
    grp.Source = [box]; grp.addProjection("Front"); grp.addProjection("Top"); grp.addProjection("Right")
    d.recompute(); events(4000); d.recompute()
    front = [v for v in grp.Views if v.Type == "Front"][0]
    dim = d.addObject("TechDraw::DrawViewDimension", "Dimension"); dim.Type = "Distance"
    dim.References2D = [(front, "Edge0")]; page.addView(dim)
    d.recompute(); events(4000); d.recompute(); events(1000)
    f = os.path.join(tdir, "pr33158.FCStd")
    d.saveAs(f); App.closeDocument(d.Name); events(500)

    class Obs:
        hits = []
        def slotChangedObject(self, obj, prop):
            doc = getattr(obj, "Document", None)
            if doc is not None and not getattr(doc, "Restoring", False) and prop not in ("Label2",):
                self.hits.append("%s.%s" % (obj.Name, prop))
    obs = Obs(); App.addDocumentObserver(obs)
    d = App.openDocument(f); events(6000)
    App.removeDocumentObserver(obs)
    out.append("properties written after restore: %s" % sorted(set(obs.hits)))
    m, touched, undo = state(d)
    out.append("open: Gui Modified=%s touched=%s undo=%s" % (m, touched, undo))
    out.append(("REPRODUCED" if m else "NOT_REPRODUCED") + " (open) the unchanged drawing is modified after opening")

    g = Gui.getDocument(d.Name)
    d.save()  # save once more so the next steps start from a file written after a full open
    App.closeDocument(d.Name); events(500)
    d = App.openDocument(f); events(6000)
    g = Gui.getDocument(d.Name)
    g.Modified = False  # measure the next steps alone
    events(500)
    m0 = g.Modified
    vp = g.getObject("Page")
    vp.doubleClicked(); events(3000)
    m, touched, undo = state(d)
    out.append("show page (was Modified=%s): Gui Modified=%s touched=%s undo=%s" % (m0, m, touched, undo))
    out.append(("REPRODUCED" if (m and not m0) else "NOT_REPRODUCED") + " (show) showing the page marks the drawing modified")

    g.Modified = False
    events(500)
    if not g.Modified:
        pdf = os.path.join(tdir, "p.pdf")
        TechDrawGui.exportPageAsPdf(d.getObject("Page"), pdf); events(6000)
        m2, touched, undo = state(d)
        out.append("export pdf (size %d): Gui Modified=%s touched=%s undo=%s" % (os.path.getsize(pdf) if os.path.exists(pdf) else -1, m2, touched, undo))
        out.append(("REPRODUCED" if m2 else "NOT_REPRODUCED") + " (export) exporting the page marks the drawing modified")
    else:
        out.append("export step skipped: the document was already modified before it")
except Exception:
    out.append("ERROR " + traceback.format_exc())
print("\n".join(out))
App.Console.PrintMessage("\n".join(out) + "\n")
open(os.path.join(tempfile.gettempdir(), "pr33158_out.txt"), "w").write("\n".join(out))
os._exit(0)
