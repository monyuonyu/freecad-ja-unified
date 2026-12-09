# Issue 15795: TechDraw complex section through screws (Fasteners) empty with Aligned strategy;
# the weekly build is also said to segfault when opening the original file.
import os
import FreeCAD as App, sys
fn = sys.argv[-1] if sys.argv[-1].endswith(".FCStd") else os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/15795/a/test-thread-section-box.FCStd"
print("opening", fn, flush=True)
d = App.openDocument(fn)
print("opened", flush=True)
for o in d.Objects:
    if o.TypeId.startswith("TechDraw::DrawComplexSection") or o.TypeId.startswith("TechDraw::DrawViewSection"):
        print(o.Name, o.TypeId, "strategy", getattr(o, "ProjectionStrategy", None), flush=True)
for o in d.Objects: o.touch()
d.recompute()
# the section is computed in a worker thread (QtConcurrent); wait and pump events
import time
try:
    from PySide import QtCore
    app = QtCore.QCoreApplication.instance()
except Exception:
    app = None
def pump(sec):
    t = time.time()
    while time.time() - t < sec:
        if app: app.processEvents()
        time.sleep(0.2)
prev = None
for i in range(60):
    pump(1)
    cur = [len(o.getVisibleEdges()) for o in d.Objects if o.TypeId.startswith("TechDraw::DrawComplexSection")]
    if cur == prev and all(cur): break
    prev = cur
print("waited", i + 1, "s; event loop", bool(app), flush=True)
res = []
for o in d.Objects:
    if o.TypeId.startswith("TechDraw::DrawComplexSection"):
        es = o.getVisibleEdges()
        faces = len(o.getFaces()) if hasattr(o, "getFaces") else None
        print(o.Name, o.ProjectionStrategy, o.State, "visible edges", len(es), "faces", faces, flush=True)
        if o.ProjectionStrategy in ("Aligned", "NoParallel") and (len(es) == 0 or "Invalid" in o.State): res.append(o.Name)
pump(5)
print(("REPRODUCED: empty/invalid aligned complex section " + str(res)) if res else "NOT_REPRODUCED (no crash, aligned section has geometry)")
