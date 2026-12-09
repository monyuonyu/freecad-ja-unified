# Issue 28291: in the reporter's crashy_crashy_f.FCStd, a Fillet or Chamfer on "Edge7" crashes FreeCAD
# (SIGSEGV on macOS, access violation on Windows). The issue does not say which body, so this opens
# the file and, for every PartDesign Body, makes a 1 mm fillet and a 1 mm chamfer on Edge7 of the
# Tip shape (the default sizes of the PartDesign tools), each in a forked child so a segfault is seen.
# Attachment: $TRIAGE_DL/28291/crashy_crashy_f.FCStd. Run with FreeCADCmd.
import os, sys
import FreeCAD

path = os.path.join(os.environ["TRIAGE_DL"], "28291", "crashy_crashy_f.FCStd")
doc = FreeCAD.openDocument(path)
doc.recompute()
bodies = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]
crashed = []
for b in bodies:
    shp = b.Shape
    print(b.Name, b.Label, "tip", b.Tip.Name if b.Tip else None, "edges", len(shp.Edges), "valid", shp.isValid())
    if len(shp.Edges) < 7:
        continue
    e = shp.Edges[6]
    print("  Edge7", e.Curve.__class__.__name__, "len %.3f" % e.Length)
    for op in ("fillet", "chamfer"):
        sys.stdout.flush()
        pid = os.fork()
        if pid == 0:
            try:
                r = shp.makeFillet(1.0, [e]) if op == "fillet" else shp.makeChamfer(1.0, [e])
                print("  %s ok valid=%s" % (op, r.isValid()))
            except Exception as ex:
                print("  %s raised %s: %s" % (op, type(ex).__name__, ex))
            sys.stdout.flush()
            os._exit(0)
        _, st = os.waitpid(pid, 0)
        if os.WIFSIGNALED(st):
            print("  %s: child killed by signal %d" % (op, os.WTERMSIG(st)))
            crashed.append((b.Name, op))
if crashed:
    print("REPRODUCED (crash in %s)" % crashed)
else:
    print("NOT_REPRODUCED (fillet/chamfer on Edge7 of every body's tip returned or raised without crashing)")
