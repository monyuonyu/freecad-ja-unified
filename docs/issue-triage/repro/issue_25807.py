# Issue 25807: Subtractive helix (1 turn, pitch 5 < profile height 20) leaves a "wall" artifact.
import os
import FreeCAD as App, math
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/25807/x/Subtractive helix 11rc1.FCStd")
doc.recompute()
h = doc.SubtractiveHelix
print("state:", h.State)
s = h.Shape
print("solids:", len(s.Solids), "faces:", len(s.Faces), "volume: %.2f" % s.Volume)
expected = math.pi * 10**2 * 30 + math.pi * (30**2 - 10**2) * 12.5
print("expected volume (core + ramp 10..15): %.2f" % expected)
walls = [f for f in s.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.BoundBox.YMin) < 1e-6 and abs(f.BoundBox.YMax) < 1e-6]
for f in walls:
    print("plane face at y=0: area %.1f z %.1f..%.1f" % (f.Area, f.BoundBox.ZMin, f.BoundBox.ZMax))
if "Invalid" in h.State or any(f.BoundBox.ZMax > 15.5 for f in walls):
    print("REPRODUCED: wall face at the helix start (z above the ramp) and/or feature error")
else:
    print("NOT_REPRODUCED")
