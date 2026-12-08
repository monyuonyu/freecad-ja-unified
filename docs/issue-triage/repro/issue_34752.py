# Issue 34752: a typo in a unit ("1 metre" = 1 m + 1 e(?) ... units side by side that the parser adds up)
# makes Units.Quantity / Units.Unit / Units.parseQuantity let a C++ Base::Exception through the
# interpreter: try/except cannot catch it and the process ends.
# Check: in a child FreeCADCmd, wrap each call in try/except BaseException and print what came back.
# The child must survive every call and get a Python exception; a dead child or no exception is the bug.
import os, sys, subprocess

CASES = [
    'FreeCAD.Units.Quantity("1 metre")',
    'FreeCAD.Units.Quantity("1 m 5 s")',
    'FreeCAD.Units.Unit("1 metre")',
    'FreeCAD.Units.parseQuantity("1 metre")',
    'FreeCAD.Units.Quantity(1.0, "1 metre")',
]

if os.environ.get("I34752_CHILD"):
    import FreeCAD
    code = os.environ["I34752_CHILD"]
    try:
        eval(code)
        print("CHILD no-exception"); sys.stdout.flush()
    except BaseException as e:
        print("CHILD caught %s: %s" % (type(e).__name__, e)); sys.stdout.flush()
    os._exit(0)

exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
bad = []
for code in CASES:
    env = dict(os.environ, I34752_CHILD=code)
    r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=120)
    got = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
    tail = (r.stdout + r.stderr).strip().splitlines()[-2:]
    print("%-45s rc=%s %s %s" % (code, r.returncode, got[0] if got else "(no child line)", "" if got else tail))
    if not got or not got[0].startswith("CHILD caught"):
        bad.append(code)
if bad:
    print("REPRODUCED: not catchable in Python: %s" % ", ".join(bad))
else:
    print("NOT_REPRODUCED: every call gave a Python exception")
