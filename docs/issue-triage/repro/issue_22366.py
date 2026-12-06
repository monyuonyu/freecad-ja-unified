# Issue 22366: Check Geometry with "Run boolean operation check" on a large mesh-derived shape crashes
# (stack smashing inside OCC BOPDS_IteratorSI::Intersect, via BOPAlgo_CheckerSI).
# Headless equivalent: Shape.check(True) runs the BOP argument analyzer. Run in a child process
# so a crash is observed as a return code.
import FreeCAD as App, sys, os, subprocess, time
FILE = "/home/shota/upstream-prep/issue-pilot/dl/22366/Sabre_V3_Hull.FCStd"
if os.environ.get("I22366_CHILD"):
    doc = App.openDocument(FILE)
    s = doc.Objects[0].Shape
    print("CHILD faces", len(s.Faces)); sys.stdout.flush()
    t = time.time()
    try:
        s.check(True)
        print("CHILD check(True) passed %.0fs" % (time.time() - t))
    except Exception as e:
        print("CHILD check(True) raised (no crash) %.0fs: %s" % (time.time() - t, str(e)[:300]))
    sys.stdout.flush(); os._exit(0)
exe = "/home/shota/freecad-src/build/release/bin/FreeCADCmd"
try:
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I22366_CHILD="1"),
                       capture_output=True, text=True, timeout=1500)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("CHILD")))
    print("stderr tail:", r.stderr[-400:])
    if "CHILD check(True)" in r.stdout:
        print("NOT_REPRODUCED (child returned normally, rc %d)" % r.returncode)
    else:
        print("REPRODUCED (child died, rc %d)" % r.returncode)
except subprocess.TimeoutExpired:
    print("NOT_DECIDED (timed out after 1500 s)")
