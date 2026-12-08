# Issue 21665: Fillet on a tapered pad fails depending on the taper angle (-2.8 works, -2.9 fails).
# Uses the maintainer's minimal BREPs from the issue (OCCT issue 1427): fillet edge 12 with r=1 on
# tapered_2_8 and tapered_2_9 and check that both succeed with a valid solid.
import os, Part
d = os.environ["TRIAGE_DL"] + "/21665/"
out = {}
for n in ("tapered_2_8", "tapered_2_9"):
    s = Part.read(d + n + ".brep")
    try:
        r = s.makeFillet(1.0, [s.Edges[11]])
        out[n] = "ok valid=%s vol=%.3f" % (r.isValid(), r.Volume)
    except Exception as e:
        out[n] = "fail %s" % e
    print(n, out[n])
if any(v.startswith("fail") or "valid=False" in v for v in out.values()):
    print("REPRODUCED:", out)
else:
    print("NOT_REPRODUCED:", out)
