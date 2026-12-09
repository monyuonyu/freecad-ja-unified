# Issue 18151: spring STEP file imports slowly and renders wrongly. Check shape validity / timing.
import os
import FreeCAD as App, Part, time
f = os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/18151/304209.stp"
t = time.time()
s = Part.Shape(); s.read(f)
print("read %.1fs" % (time.time() - t), "valid", s.isValid(), "solids", len(s.Solids), "faces", len(s.Faces), "vol %.3f" % (s.Volume if s.Solids else 0))
bb = s.BoundBox; print("bbox", bb)
for i, fc in enumerate(s.Faces):
    print(" face", i, fc.Surface.__class__.__name__, "area %.3f" % fc.Area, "valid", fc.isValid())
t = time.time()
s.tessellate(0.01)
print("tessellate %.1fs" % (time.time() - t))
bad = []
try:
    s.check(True)
except Exception as e:
    bad.append(str(e)[:500])
print("check:", bad or "ok")
print("REPRODUCED: shape invalid" if (not s.isValid() or bad) else "NOT_REPRODUCED: shape valid")
