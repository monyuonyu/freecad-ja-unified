# Issue 33798: a TechDraw page that was never opened in a window: TechDrawGui.exportPageAsPdf() segfaults in
# PagePrinter::printPdf, exportPageAsSvg() writes the views without the frame/title block (template).
# GUI (xvfb). The scenario runs in a child FreeCAD GUI so a segfault is observed: box, page with an ISO
# template and one view, recompute, page NOT opened; export SVG then PDF. Checks the child's exit, the PDF
# size, and whether the SVG holds the template's frame (the template field text "ISO 2768-m").
import os, sys, subprocess, tempfile
def say(*a):
    sys.__stdout__.write(" ".join(str(x) for x in a) + "\n"); sys.__stdout__.flush()
mode = os.environ.get("I33798_CHILD")
if mode:
    import FreeCAD as App, FreeCADGui as Gui
    from PySide import QtCore
    def events(ms=300):
        loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
    def run():
        import TechDrawGui
        doc = App.newDocument("T33798")
        box = doc.addObject("Part::Box", "Box")
        page = doc.addObject("TechDraw::DrawPage", "Page")
        tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
        tpl.Template = App.getResourceDir() + "Mod/TechDraw/Templates/ISO/A4_Landscape_ISO5457_minimal.svg"
        page.Template = tpl
        view = doc.addObject("TechDraw::DrawViewPart", "View")
        page.addView(view); view.Source = [box]
        doc.recompute()
        for _ in range(10): events(300)
        TechDrawGui.exportPageAsSvg(page, mode + ".svg")
        say("CHILD SVG done")
        TechDrawGui.exportPageAsPdf(page, mode + ".pdf")
        say("CHILD PDF done")
        os._exit(0)
    QtCore.QTimer.singleShot(500, run)
else:
    import FreeCAD as App
    tmp = tempfile.mkdtemp()
    base = os.path.join(tmp, "unopened")
    exe = os.path.join(App.getHomePath(), "bin", "FreeCAD")
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I33798_CHILD=base),
                       capture_output=True, text=True, timeout=300)
    pdf = os.path.getsize(base + ".pdf") if os.path.exists(base + ".pdf") else -1
    svg = open(base + ".svg", errors="replace").read() if os.path.exists(base + ".svg") else ""
    say("child rc", r.returncode, "| stdout:", " / ".join(l for l in r.stdout.splitlines() if l.startswith("CHILD")))
    say("pdf bytes", pdf, "| svg bytes", len(svg), "| svg has template text:", ("2768" in svg))
    crashed = "CHILD PDF done" not in r.stdout or pdf <= 0
    notpl = svg and not ("2768" in svg)
    if crashed or notpl:
        say("REPRODUCED:", "PDF export crashed/empty" if crashed else "", "SVG lacks template" if notpl else "")
    else:
        say("NOT_REPRODUCED: PDF written and SVG has the template")
    os._exit(0)
