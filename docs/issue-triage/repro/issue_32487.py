# Issue 32487: a thread made with AdditiveHelix + Fillet, then a Pad filling the core, gives a
# broken body. Opens the reporter's TestScrew2.FCStd, recomputes and checks the Pad result
# (validity, number of solids, volume versus Fillet + Pad add-sub shape).
import os, shutil, tempfile
import FreeCAD as App, Part

src = os.path.join(os.environ["TRIAGE_DL"], "32487", "TestScrew2.FCStd")
tmp = tempfile.mkdtemp(); path = os.path.join(tmp, "t32487.FCStd"); shutil.copy(src, path)
doc = App.openDocument(path)
doc.recompute()
for n in ("AdditiveHelix", "Fillet", "Pad"):
    o = doc.getObject(n); s = o.Shape
    print(n, o.State, "valid", s.isValid(), "solids", len(s.Solids), "vol", round(s.Volume, 3))
fil = doc.getObject("Fillet").Shape; pad = doc.getObject("Pad")
addsub = pad.AddSubShape
fuse = fil.fuse(addsub)
print("plain fuse of Fillet and Pad tool: valid", fuse.isValid(), "solids", len(fuse.Solids), "vol", round(fuse.Volume, 3))
s = pad.Shape
chk = None
try:
    s.check(True)
except Exception as ex:
    chk = str(ex).replace("No error", "").strip()[:300]
print("Pad check:", chk)
if (not s.isValid()) or len(s.Solids) != 1 or chk:
    print("REPRODUCED Pad result is broken: valid", s.isValid(), "solids", len(s.Solids))
else:
    print("NOT_REPRODUCED Pad result is one valid solid, vol", round(s.Volume, 3))
shutil.rmtree(tmp, ignore_errors=True)
