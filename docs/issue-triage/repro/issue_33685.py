# Issue 33685: after objects whose expressions use spreadsheet aliases are deleted (or their document closed),
# changing the sheet and recomputing segfaults in App::DocumentObject::enforceRecompute (26.3 RC1/RC2, main).
# Check: three variants from the report, each in a child FreeCADCmd so a segfault is observed:
#   A) PartDesign Pad with Length = params.hh, pad deleted, sheet changed, recompute
#   B) two FeaturePython objects using <<Cfg>>.largeur, one deleted, sheet changed; the survivor must follow
#   C) a dependent document using Src#params.bh closed, source sheet changed, recompute
import FreeCAD as App, os, sys, subprocess, tempfile
mode = os.environ.get("I33685_CHILD")
if mode == "A":
    import Part
    V = App.Vector
    d = App.newDocument('F')
    sheet = d.addObject('Spreadsheet::Sheet', 'params')
    sheet.set('B1', '=10'); sheet.setAlias('B1', 'hh'); d.recompute()
    body = d.addObject('PartDesign::Body', 'Body')
    xy = next(f for f in body.Origin.OriginFeatures if f.Role == 'XY_Plane')
    sk = body.newObject('Sketcher::SketchObject', 'Sketch'); sk.AttachmentSupport = [(xy, '')]; sk.MapMode = 'FlatFace'
    p = [V(0,0,0), V(20,0,0), V(20,20,0), V(0,20,0)]
    for i in range(4): sk.addGeometry(Part.LineSegment(p[i], p[(i+1)%4]))
    pad = body.newObject('PartDesign::Pad', 'Pad'); pad.Profile = sk
    pad.setExpression('Length', 'params.hh'); d.recompute()
    body.removeObject(pad); d.removeObject('Pad'); d.recompute()
    sheet.set('B1', '=12'); d.recompute()
    print("CHILD OK"); sys.stdout.flush(); os._exit(0)
elif mode == "B":
    import Part
    class P:
        def __init__(self, o):
            o.addProperty("App::PropertyLength", "L"); o.Proxy = self
        def execute(self, o):
            o.Shape = Part.makeBox(float(o.L), 10, 10)
    d = App.newDocument("t")
    s = d.addObject("Spreadsheet::Sheet", "Cfg")
    s.set("A1", "80mm"); s.setAlias("A1", "largeur"); d.recompute()
    o = d.addObject("Part::FeaturePython", "O"); P(o); o.setExpression("L", "<<Cfg>>.largeur"); d.recompute()
    b = d.addObject("Part::FeaturePython", "B"); P(b); b.setExpression("L", "<<Cfg>>.largeur"); d.recompute()
    d.removeObject(b.Name)
    s.set(s.getCellFromAlias("largeur"), "100mm"); d.recompute()
    print("CHILD OK survivor L=%s" % float(o.L)); sys.stdout.flush(); os._exit(0)
elif mode == "C":
    import Part
    tmp = tempfile.mkdtemp()
    src = App.newDocument("Src")
    sheet = src.addObject("Spreadsheet::Sheet", "params")
    sheet.set("B2", "=10"); sheet.setAlias("B2", "bh"); src.recompute()
    src.saveAs(os.path.join(tmp, "Src.FCStd"))
    for i in range(3):
        dep = App.newDocument("Dep%d" % i); dep.saveAs(os.path.join(tmp, "Dep%d.FCStd" % i))
        body = dep.addObject("PartDesign::Body", "Body")
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]; sk.MapMode = "FlatFace"
        pts = [App.Vector(0, 0, 0), App.Vector(40, 0, 0), App.Vector(40, 40, 0), App.Vector(0, 40, 0)]
        for k in range(4): sk.addGeometry(Part.LineSegment(pts[k], pts[(k + 1) % 4]))
        pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk
        pad.setExpression("Length", "Src#params.bh"); dep.recompute(); dep.save()
        App.closeDocument(dep.Name)
        sheet.set("B2", "=%d" % (11 + i)); src.recompute()
    print("CHILD OK"); sys.stdout.flush(); os._exit(0)
exe = os.path.join(App.getHomePath(), "bin", "FreeCADCmd")
bad = []
for m in "ABC":
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I33685_CHILD=m), capture_output=True, text=True, timeout=300)
    line = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
    print("variant", m, "rc", r.returncode, line[0] if line else "NO RESULT")
    if not line or (m == "B" and "L=100" not in line[0]):
        bad.append(m)
print(("REPRODUCED: variants %s crash or keep the stale value" % bad) if bad else "NOT_REPRODUCED: all three variants survive and the survivor follows the sheet")
