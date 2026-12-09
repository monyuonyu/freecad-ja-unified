# Issue 26802: opening a file with a bitmap (PNG) TechDraw hatch prints
# "QBrush: Incorrect use of TexturePattern". Run with run_gui.sh; the Qt warning goes to stderr,
# so this script only opens the pages; the caller greps the output (see run line below).
#   ./run_gui.sh issue_26802.py 300 2>&1 | grep -c "QBrush: Incorrect use of TexturePattern"
import FreeCAD as App, FreeCADGui as Gui, sys, os
from PySide import QtWidgets
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26802/doc.FCStd")
pages = [o for o in doc.Objects if o.TypeId == "TechDraw::DrawPage"]
hatches = [o.Name for o in doc.Objects if o.TypeId == "TechDraw::DrawHatch"]
geoh = [o.Name for o in doc.Objects if o.TypeId == "TechDraw::DrawGeomHatch"]
sys.stderr.write("pages %s hatches(bitmap/svg) %s geomhatches %s\n" % ([p.Name for p in pages], hatches, geoh))
for p in pages:
    p.ViewObject.doubleClicked()
    for _ in range(50):
        QtWidgets.QApplication.processEvents()
doc.recompute()
for _ in range(100):
    QtWidgets.QApplication.processEvents()
sys.stderr.write("PAGES_SHOWN\n"); sys.stderr.flush()
os._exit(0)
