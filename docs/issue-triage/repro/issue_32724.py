# PR 32724 (TechDraw object removal iterator; issue 33799): DrawViewCollection::unsetupObject
# iterates Views.getValues() while removeObject() on each item mutates that same list, so a
# projection group's items can be skipped (left behind as orphans) or the loop can crash.
# (DrawPage::unsetupObject has the same pattern upstream; ours already removes by name.)
# Check (in a child process, so a segfault is observed): a page with a projection group of 5 items
# (+ a plain view); remove the group, and separately remove the whole page. After each, no crash and
# no ProjGroupItem left in the document.
import FreeCAD, os, sys, subprocess

mode = os.environ.get("P32724_CHILD")
if mode:
    doc = FreeCAD.newDocument("repro")
    box = doc.addObject("Part::Box", "Box")
    page = doc.addObject("TechDraw::DrawPage", "Page")
    tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    tpl.Template = os.path.join(FreeCAD.getResourceDir(), "Mod", "TechDraw", "Templates",
                                "ISO", "A4_Landscape_ISO5457_minimal.svg")
    page.Template = tpl
    grp = doc.addObject("TechDraw::DrawProjGroup", "ProjGroup")
    page.addView(grp)
    grp.Source = [box]
    for p in ("Front", "Top", "Right", "Left", "Rear", "Bottom"):
        grp.addProjection(p)
    view = doc.addObject("TechDraw::DrawViewPart", "View")
    page.addView(view)
    view.Source = [box]
    doc.recompute()
    print("CHILD before", len(grp.Views), sorted(o.Name for o in doc.Objects if o.TypeId == "TechDraw::DrawProjGroupItem"))
    sys.stdout.flush()
    doc.removeObject("ProjGroup" if mode == "group" else "Page")
    left = sorted(o.Name for o in doc.Objects if o.TypeId == "TechDraw::DrawProjGroupItem")
    print("CHILD left", left)
    sys.stdout.flush()
    os._exit(0)

exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
bad = []
for mode in ("group", "page"):
    for run in range(2):
        env = dict(os.environ, P32724_CHILD=mode)
        r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=200)
        before = [l for l in r.stdout.splitlines() if l.startswith("CHILD before")]
        lines = [l for l in r.stdout.splitlines() if l.startswith("CHILD left")]
        print(mode, run, "rc", r.returncode, before[0] if before else "", lines[0] if lines else "NO RESULT")
        if not lines or lines[0] != "CHILD left []":
            bad.append((mode, run, r.returncode, lines[0] if lines else "crash"))
print("REPRODUCED (crash or leftover group items: %s)" % bad if bad else
      "NOT_REPRODUCED (removing the group or the page took every ProjGroupItem, no crash, 4/4)")
