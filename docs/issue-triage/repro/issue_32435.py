# Issue 32435: STEP export of the attached part shows a "cone" in a hole that the model does not have
# (the reporter later saw the same in OBJ/STL, and turning Refine off on some features avoided it).
# Open the file, recompute, check the Body's solid (valid, volume), write it to STEP, read it back and compare
# the volume; then turn Refine off on every feature and do the same.
import FreeCAD as App, Part, os, tempfile
fn = os.path.join(os.environ["TRIAGE_DL"], "32435", "Filament Sensor V1.FCStd")
doc = App.openDocument(fn)
body = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"][0]
tmp = tempfile.mkdtemp()
def check(tag):
    doc.recompute()
    sh = body.Shape
    vol = sh.Volume
    st = os.path.join(tmp, tag + ".step")
    sh.exportStep(st)
    back = Part.read(st)
    print("%s: valid=%s solids=%d vol=%.4f  step: valid=%s solids=%d vol=%.4f diff=%.4f" % (
        tag, sh.isValid(), len(sh.Solids), vol, back.isValid(), len(back.Solids), back.Volume, back.Volume - vol))
    return sh.isValid(), abs(back.Volume - vol) > 1e-3 * max(1.0, abs(vol)), back.isValid()
r1 = check("as_saved")
for o in doc.Objects:
    if "Refine" in o.PropertiesList:
        o.Refine = False
r2 = check("no_refine")
if not r1[0] or r1[1] or not r1[2]:
    print("REPRODUCED: with Refine the body or its STEP copy is broken (valid=%s, volume changed=%s, step valid=%s); without Refine valid=%s changed=%s" % (r1[0], r1[1], r1[2], r2[0], r2[1]))
else:
    print("NOT_REPRODUCED: the body is valid and its STEP copy has the same volume")
