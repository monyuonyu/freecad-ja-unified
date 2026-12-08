# Issue 19667: the Draft/BIM active layer (AutoGroup) button keeps the layer of another
# document after switching or closing documents. Run in the GUI (xvfb).
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
out = []
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def log(x):
    out.append(x); open("/tmp/b30_out.txt", "a").write(x + "\n")
try:
    Gui.activateWorkbench("DraftWorkbench"); events(500)
    import Draft
    tb = Gui.draftToolBar
    d1 = App.newDocument("Doc1"); events(300)
    lay = Draft.make_layer("LayerOfDoc1"); d1.recompute(); events(300)
    tb.setAutoGroup(lay.Name); events(300)
    log("doc1: autogroup=%s button=%s" % (tb.autogroup, tb.autoGroupButton.text()))
    d2 = App.newDocument("Doc2"); events(800)
    log("after switching to new Doc2: active=%s autogroup=%s button=%s" % (App.ActiveDocument.Name, tb.autogroup, tb.autoGroupButton.text()))
    stale_switch = tb.autoGroupButton.text() == "LayerOfDoc1" and App.ActiveDocument.Name == "Doc2" and not App.ActiveDocument.getObject(tb.autogroup or "")
    App.closeDocument("Doc1"); events(800)
    log("after closing Doc1: autogroup=%s button=%s" % (tb.autogroup, tb.autoGroupButton.text()))
    stale_close = tb.autoGroupButton.text() == "LayerOfDoc1"
    if stale_switch or stale_close:
        log("REPRODUCED: the button still shows Doc1's layer (switch=%s, close=%s)" % (stale_switch, stale_close))
    else:
        log("NOT_REPRODUCED: the button follows the active document")
except Exception:
    log("ERROR " + traceback.format_exc())
os._exit(0)
