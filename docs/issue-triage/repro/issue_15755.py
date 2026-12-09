# Issue 15755: PartDesign AdditiveLoft (circle -> slot) takes forever to display.
# Run with GUI FreeCAD under `timeout`. Step 1 meshes the loft with MeshPart using the GUI's deflection/angle
# (fast). Step 2 opens the document in the GUI (view provider tessellation). If step 2 never logs "opened"
# before the timeout, the GUI tessellation hang is REPRODUCED. Log: /tmp/b41_15755.log
import FreeCAD as App, FreeCADGui as Gui, time, os
from PySide import QtCore
F = os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/15755/Loft2.FCStd"   # 2nd attachment (with the loft)
log = open('/tmp/b41_15755.log', 'w')
def w(s): log.write(s + "\n"); log.flush()
def run():
    try:
        import Part, MeshPart, zipfile
        # step 1: read the stored loft shape straight from the file, mesh like the GUI would
        z = zipfile.ZipFile(F); names = ["AdditiveLoft.Shape.brp"]
        open("/tmp/b41_loft.brp", "wb").write(z.read(names[-1]))
        s = Part.Shape(); s.read("/tmp/b41_loft.brp")
        bb = s.BoundBox; defl = (bb.XLength + bb.YLength + bb.ZLength) / 300.0 * 0.5
        t = time.time(); m = MeshPart.meshFromShape(Shape=s, LinearDeflection=defl, AngularDeflection=0.5, Relative=False)
        w("step1 MeshPart deflection %.4f: %.2fs %d facets" % (defl, time.time() - t, m.CountFacets))
        w("step2 showing only the loft shape as Part::Feature in the GUI ..."); t = time.time()
        d0 = App.newDocument("only"); f = d0.addObject("Part::Feature", "L"); f.Shape = s; d0.recompute()
        for i in range(20): QtCore.QCoreApplication.processEvents()
        w("loft-only shown in %.1fs" % (time.time() - t))
        w("step2b same shape with the file's stored AngularDeflection = 1 deg ..."); t = time.time()
        f.ViewObject.AngularDeflection = 1.0
        for i in range(20): QtCore.QCoreApplication.processEvents()
        w("loft-only at 1 deg shown in %.1fs" % (time.time() - t))
        w("step3 opening the file in GUI ..."); t = time.time()
        doc = App.openDocument(F)
        for i in range(20): QtCore.QCoreApplication.processEvents()
        w("opened+rendered in %.1fs" % (time.time() - t))
        w("NOT_REPRODUCED" if time.time() - t < 10 else "REPRODUCED: GUI open took %.1fs" % (time.time() - t))
    except Exception:
        import traceback; w(traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(1500, run)
