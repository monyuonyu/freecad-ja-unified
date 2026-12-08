# Issue 16233: Save Image with a transparent background makes holes (alpha < 255) where a
# transparent object lies in front of an opaque one. GUI only (xvfb). Log: /tmp/b42/16233.log
import os, traceback
log = open("/tmp/b42/16233.log", "w")
def out(*a): print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtGui
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def run():
    doc = App.newDocument("T16233")
    back = doc.addObject("Part::Box", "Back"); back.Length = back.Width = back.Height = 10
    front = doc.addObject("Part::Box", "Front"); front.Length = front.Width = 4; front.Height = 4
    front.Placement.Base = App.Vector(3, 3, 12)  # above the big box, seen from the top
    doc.recompute(); events(300)
    front.ViewObject.Transparency = 60
    back.ViewObject.Transparency = 0
    v = Gui.getDocument(doc.Name).ActiveView
    v.viewTop(); v.fitAll(); events(400)
    p = "/tmp/b42/16233.png"
    v.saveImage(p, 400, 400, "Transparent"); events(300)
    img = QtGui.QImage(p)
    c = img.pixelColor(200, 200)          # centre: front (transparent) box over the back box
    e = img.pixelColor(120, 200)      # back box only (opaque), away from the front box
    bg = img.pixelColor(2, 2)             # background
    out("centre (transparent over opaque): rgba", c.red(), c.green(), c.blue(), c.alpha())
    out("opaque box only: alpha", e.alpha(), "background alpha", bg.alpha())
    if e.alpha() == 255 and c.alpha() < 255:
        out("REPRODUCED: pixel where a transparent object covers an opaque one has alpha", c.alpha())
    elif e.alpha() == 255 and c.alpha() == 255:
        out("NOT_REPRODUCED")
    else:
        out("UNCLEAR")
try:
    run()
except Exception:
    traceback.print_exc(file=log)
log.flush(); os._exit(0)
