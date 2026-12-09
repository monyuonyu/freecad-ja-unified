# Issue 26091: BIM Reference: switching ReferenceMode from Lightweight back to Normal leaves the view empty
# (only vertices/edges are shown until the file is reopened).
# GUI (xvfb). A box is saved to a file and referenced; the Lightweight representation is faked by
# replacing the view provider's getInventorString (a 2 mm cube). After Lightweight -> Normal the
# shaded display-mode node must again hold the box's faces (coordIndex of its SoBrepFaceSet; the
# vertices alone still give the right bounding box, which is why only points/edges were visible).
import FreeCAD as App, os, sys, tempfile
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
if not App.GuiUp:
    P("NOT_REPRODUCED (needs the GUI)")
    os._exit(0)
import FreeCADGui as Gui
import Arch
from pivy import coin

def faces(node):
    """number of face indices in the SoBrepFaceSet below node"""
    sa = coin.SoSearchAction()
    sa.setType(coin.SoType.fromName("SoBrepFaceSet"))
    sa.setInterest(coin.SoSearchAction.FIRST)
    sa.apply(node)
    path = sa.getPath()
    if not path:
        return 0
    return path.getTail().coordIndex.getNum()

src = App.newDocument("S26091")
box = src.addObject("Part::Box", "Box")
src.recompute()
fn = os.path.join(tempfile.mkdtemp(), "src26091.FCStd")
src.saveAs(fn)
App.closeDocument(src.Name)

doc = App.newDocument("T26091")
ref = Arch.makeReference(fn, "Box")
doc.recompute()
Gui.updateGui()
switch = ref.ViewObject.SwitchNode
n0 = faces(switch.getChild(1))
P("normal: face indices", n0)
ref.ViewObject.Proxy.getInventorString = lambda obj: (
    "#Inventor V2.1 ascii\nSeparator { Cube { width 2 height 2 depth 2 } }\n"
    "Separator { Cube { width 2 height 2 depth 2 } }\n")
ref.ReferenceMode = "Lightweight"
doc.recompute()
Gui.updateGui()
P("lightweight: face indices", faces(switch.getChild(1)))
ref.ReferenceMode = "Normal"
doc.recompute()
Gui.updateGui()
n = faces(switch.getChild(1))
P("back to normal: shape volume", ref.Shape.Volume, "face indices", n)
if n0 == 0:
    P("NOT_REPRODUCED (test setup: no faces in Normal mode at the start)")
elif n != n0:
    P("REPRODUCED: the shaded node has lost the box's faces after Lightweight -> Normal")
else:
    P("NOT_REPRODUCED: the box is shown again")
os._exit(0)
