# Issue 23142: an Arch/BIM Reference to a whole FCStd file also shows the hidden inputs of a
# boolean (box + cylinder of a Part Common) instead of only the visible result.
import FreeCAD as App, Part, shutil, os, tempfile
import Arch
src = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b21_23142/Test-Cutout.FCStd"
tmp = tempfile.mkdtemp(); f = os.path.join(tmp, "Test-Cutout.FCStd"); shutil.copy(src, f)
s = App.openDocument(f)
visible = [o for o in s.Objects if o.Visibility and hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Solids]
hidden = [o.Name for o in s.Objects if not o.Visibility and hasattr(o, "Shape") and o.Shape.Solids]
vis_solids = sum(len(o.Shape.Solids) for o in visible)
print("visible:", [o.Name for o in visible], "solids", vis_solids, "| hidden with solids:", hidden)
App.closeDocument(s.Name)
doc = App.newDocument("Ref")
ref = Arch.makeReference(f)
doc.recompute()
n = len(ref.Shape.Solids)
print("reference solids:", n, "volume %.1f" % ref.Shape.Volume)
if n > vis_solids:
    print("REPRODUCED: whole-file reference includes hidden objects (%d solids, %d visible)" % (n, vis_solids))
else:
    print("NOT_REPRODUCED: reference only has the visible solids")
