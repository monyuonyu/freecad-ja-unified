# Issue 16257: Pad shows a flat "surface" artifact (a square) at certain Deviation/AngularDeflection.
# GUI (xvfb, run_gui.sh): read the triangles the Part view provider sends to Coin for Face1 of the Pad
# (file's Deviation=1, AngularDeflection=10). BRepMesh leaves that ring face without triangles, and
# ViewProviderPartExt fell back to Part::Tools::triangulationOfFace(), meant for infinite faces, which
# meshes the surface over the face's whole UV box: 2 triangles, area 6561 (81x81) for a face of 485.28.
# (The earlier headless version of this script meshed with MeshPart only and did not reach that code.)
import os, sys, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
OUT = os.environ.get("RLOG", "/tmp/issue_16257.log")
LOG = open(OUT, "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
    print(*a)
def run():
    try:
        from pivy import coin
        doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/16257/t.zip"); doc.recompute()
        Gui.updateGui()
        bad = []
        for o in doc.Objects:
            if not o.TypeId.startswith("PartDesign::") or o.TypeId == "PartDesign::Body":
                continue
            vp = o.ViewObject
            sa = coin.SoSearchAction(); sa.setType(coin.SoType.fromName("SoBrepFaceSet")); sa.setInterest(coin.SoSearchAction.ALL); sa.apply(vp.RootNode)
            sb = coin.SoSearchAction(); sb.setType(coin.SoCoordinate3.getClassTypeId()); sb.setInterest(coin.SoSearchAction.ALL); sb.apply(vp.RootNode)
            if not sa.getPaths().getLength() or not sb.getPaths().getLength():
                continue
            fs = sa.getPaths()[0].getTail(); co = sb.getPaths()[0].getTail()
            pts = [App.Vector(*co.point[i].getValue()) for i in range(co.point.getNum())]
            ci = [fs.coordIndex[i] for i in range(fs.coordIndex.getNum())]
            pi = [fs.partIndex[i] for i in range(fs.partIndex.getNum())]
            k0 = 0
            for f, n in zip(o.Shape.Faces, pi):
                area = 0.0
                for k in range(k0, k0 + n):
                    a, b, c = [pts[ci[4 * k + j]] for j in range(3)]
                    area += (b - a).cross(c - a).Length / 2
                k0 += n
                if area > f.Area * 1.2:
                    bad.append((o.Name, n, round(area, 3), round(f.Area, 3)))
            log(o.Name, "Deviation", vp.Deviation, "AngularDeflection", vp.AngularDeflection,
                "triangles per face", pi[:8])
        log("faces drawn larger than the face (name, triangles, drawn area, face area):", bad)
        log("REPRODUCED: a face is drawn as its whole bounding square" if bad else
            "NOT_REPRODUCED: every face is drawn within its own area")
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    sys.stdout.flush()
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
