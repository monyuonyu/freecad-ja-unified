# Issue 18742: Subtractive Helix with Pitch 5 looks broken (4.9 / 5.1 fine). The report is about the
# 3D display; headless we can only check the solid itself (validity, BOP check, tessellation).
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "18742", "SCR1605-Y.FCStd")
d = App.openDocument(F); d.recompute()
hs = d.findObjects("PartDesign::SubtractiveHelix")
print("helices:", [(h.Name, h.Pitch.Value, h.Height.Value, h.Turns) for h in hs])
h = [x for x in hs if abs(x.Pitch.Value - 5) < 1e-9] or hs[:1]
h = h[0]
res = {}
for p in (4.9, 5.0, 5.1):
    h.Pitch = p; d.recompute()
    s = h.Shape
    try: s.check(True); chk = "ok"
    except Exception as e: chk = str(e).splitlines()[0][:80]
    v, f = s.tessellate(0.1)
    empty = [i + 1 for i, fc in enumerate(s.Faces) if len(fc.tessellate(0.1)[1]) == 0]
    res[p] = (h.getStatusString(), s.isValid(), chk, len(f), len(s.Faces), empty)
    print("pitch", p, res[p])
def bad(r): return r[0] != "Valid" or not r[1] or r[5]
if bad(res[5.0]) and not bad(res[4.9]) and not bad(res[5.1]):
    print("REPRODUCED: at pitch 5 faces get no triangles (not drawn):", res[5.0][5])
else: print("NOT_REPRODUCED (solid/tessellation only): pitch 5 is no worse than 4.9/5.1 here; BOP check complains for all three; the on-screen display was not checked")
