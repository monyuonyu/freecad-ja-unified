# Issue 33799: TechDraw: doc.removeObject('Page') on a page with a view and two dimensions
# segfaults in DrawPage::unsetupObject (views removed while iterating Page.Views), and/or leaves
# the view and dimensions behind with "NameError: Unknown document '{}'".
# Check (in a child process, so a segfault is observed): after removing the page, no crash and
# no View/dimension/Template is left in the document. Both same-session and after save+reopen.
import FreeCAD, os, sys, subprocess, tempfile
mode = os.environ.get("I33799_CHILD")
if mode:
    path = os.environ["I33799_PATH"]
    if mode == "reopen":
        doc = FreeCAD.openDocument(path)
    else:
        doc = FreeCAD.newDocument("repro")
        box = doc.addObject("Part::Box", "Box")
        page = doc.addObject("TechDraw::DrawPage", "Page")
        tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
        tpl.Template = os.path.join(FreeCAD.getResourceDir(), "Mod", "TechDraw", "Templates",
                                    "ISO", "A4_Landscape_ISO5457_minimal.svg")
        page.Template = tpl
        view = doc.addObject("TechDraw::DrawViewPart", "View")
        page.addView(view)
        view.Source = [box]
        view.Direction = (0, -1, 0); view.XDirection = (1, 0, 0)
        doc.recompute()
        for name, ref, typ in (("dimW", "Edge0", "DistanceX"), ("dimH", "Edge1", "DistanceY")):
            d = doc.addObject("TechDraw::DrawViewDimension", name)
            page.addView(d)
            d.Type = typ
            d.References2D = [(view, ref)]
        doc.recompute()
        doc.saveAs(path)
    doc.removeObject("Page")
    left = [o.Name for o in doc.Objects if o.TypeId.startswith("TechDraw::")]
    print("CHILD left", left); sys.stdout.flush()
    os._exit(0)
exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else "/home/shota/freecad-src/build/release/bin/FreeCADCmd"
path = os.path.join(tempfile.mkdtemp(), "repro_page_del.FCStd")
bad = []
for mode in ("same", "reopen"):
    for run in range(2):
        env = dict(os.environ, I33799_CHILD=mode, I33799_PATH=path)
        r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=200)
        lines = [l for l in r.stdout.splitlines() if l.startswith("CHILD left")]
        errs = [l for l in (r.stdout + r.stderr).splitlines() if "Unknown document" in l or "error while deleting" in l]
        print(mode, run, "rc", r.returncode, lines[0] if lines else "NO RESULT", errs[:2])
        if not lines or lines[0] != "CHILD left []" or errs:
            bad.append((mode, run, r.returncode))
print("REPRODUCED (crash or leftovers: %s)" % bad if bad else
      "NOT_REPRODUCED (page removal took the view, both dimensions and the template, no crash, 4/4)")
