# Issue 13755: opening (double-clicking) an embedded Text Document marks a freshly reopened file as modified
# Needs the GUI: creates a doc with App::TextDocument, saves, reopens, calls ViewObject.doubleClicked() and checks isModified().
import FreeCAD as App, os, sys, tempfile
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
if not App.GuiUp:
    P("NOT_REPRODUCED (needs the GUI)")
    sys.exit(0)
import FreeCADGui as Gui
p = os.path.join(tempfile.mkdtemp(), "t.FCStd")
doc = App.newDocument("T")
t = doc.addObject("App::TextDocument", "Text")
t.Text = "hello"
doc.recompute()
doc.saveAs(p)
App.closeDocument(doc.Name)
doc = App.openDocument(p)
Gui.updateGui()
P("after reopen: modified", doc.isTouched(), Gui.getDocument(doc.Name).Modified)
before = Gui.getDocument(doc.Name).Modified
doc.getObject("Text").ViewObject.doubleClicked()
Gui.updateGui()
after = Gui.getDocument(doc.Name).Modified
P("after doubleClicked: modified", after)
P("REPRODUCED (document marked modified by opening the text editor)" if (after and not before) else "NOT_REPRODUCED")
os._exit(0)
