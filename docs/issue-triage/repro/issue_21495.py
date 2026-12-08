# Issue 21495: Building US (ft-in) unit schema: "-10'5\"" should be -125 in, not -115 in (-9'7")
import FreeCAD as App
expected = -125 * 25.4
got = {}
for s in ["-10'5\"", "-10' 5\"", "-10ft 5in", "-10' -5\""]:
    try:
        got[s] = App.Units.Quantity(s).Value
    except Exception as e:
        got[s] = "ERR %s" % e
for k, v in got.items():
    print(repr(k), "->", v, "mm", "(%.3f in)" % (v / 25.4) if isinstance(v, float) else "")
bad = [k for k in ["-10'5\"", "-10' 5\""] if not isinstance(got[k], float) or abs(got[k] - expected) > 1e-6]
if bad:
    print("REPRODUCED: negative feet-inches parsed as -10ft + 5in, not -(10ft 5in):", bad)
else:
    print("NOT_REPRODUCED: -10'5\" reads as -125 in")
