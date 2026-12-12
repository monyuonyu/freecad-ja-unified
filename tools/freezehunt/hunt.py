# 画面ありの FreeCAD の中で一連の操作を流し、窓が止まった時間を測る。
#   FH_MODEL=<file> FH_KIND=<kind> FH_OUT=<dir> freecad hunt.py
# 測るもの:
#   - 各操作そのものにかかった時間（その間、窓は応答していない）
#   - 操作が終わったあとの待ち時間の間に起きた止まり（後から走る処理・描画）
# 20 ms ごとの時計が止まっていたら、Python の呼び出し場所を faulthandler で書き出す。
# C++ の呼び出し場所は外の見張り（sampler.py）が gdb で拾う（心拍ファイルを見る）。
import faulthandler
import json
import os
import random
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

MODEL = os.environ["FH_MODEL"]
KIND = os.environ.get("FH_KIND", "boxes")
OUT = os.environ.get("FH_OUT", "/tmp/fh")
os.makedirs(OUT, exist_ok=True)
RES = open(os.path.join(OUT, "steps.jsonl"), "a")
STK = open(os.path.join(OUT, "pystacks.txt"), "a")
BEAT = os.path.join(OUT, "beat")
STEP = os.path.join(OUT, "step")
# Yama の ptrace_scope=1 でも外の見張り（sampler.py）の gdb が覗けるようにする
try:
    import ctypes
    ctypes.CDLL(None).prctl(0x59616D61, ctypes.c_ulong(-1 & 0xFFFFFFFFFFFFFFFF), 0, 0, 0)  # PR_SET_PTRACER_ANY
except Exception:  # noqa: BLE001
    pass
with open(os.path.join(OUT, "pid"), "w") as f:
    f.write(str(os.getpid()))

AFTER_MS = 1500
rnd = random.Random(7)
state = {"last": time.perf_counter(), "phase": "start", "gaps": [], "ticks": 0, "modals": []}


def set_phase(name):
    state["phase"] = name
    with open(STEP + ".tmp", "w") as f:
        f.write(name)
    os.replace(STEP + ".tmp", STEP)
    STK.write("=== %s\n" % name)
    STK.flush()


def tick():
    now = time.perf_counter()
    gap = now - state["last"]
    state["last"] = now
    if gap > 0.1:
        state["gaps"].append(round(gap * 1000))
    faulthandler.dump_traceback_later(0.5, repeat=True, file=STK)
    state["ticks"] += 1
    if state["ticks"] % 5 == 0:
        with open(BEAT, "w") as f:
            f.write("%.3f" % time.time())
    if state["ticks"] % 25 == 0:
        w = QtWidgets.QApplication.activeModalWidget()
        if w is not None:
            state["modals"].append("%s: %s" % (type(w).__name__, w.windowTitle()))
            w.close()


timer = QtCore.QTimer()
timer.setInterval(20)
timer.timeout.connect(tick)
timer.start()


def doc():
    return App.ActiveDocument


def view():
    return Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None


def objs():
    return doc().Objects if doc() else []


def open_model():
    if MODEL.lower().endswith((".step", ".stp")):
        # File > Open and File > Import go through ImportGui, not Import
        import ImportGui
        d = App.newDocument("imported")
        ImportGui.insert(MODEL, d.Name)
    else:
        App.openDocument(MODEL)


def rotate():
    v = view()
    for k in range(12):
        a = k * 30
        v.setCameraOrientation(App.Rotation(App.Vector(1, 1, 0.3), a).Q)
        QtWidgets.QApplication.processEvents()


def select_some():
    os_ = [o for o in objs() if hasattr(o, "Shape") or o.TypeId == "App::Link"]
    for o in rnd.sample(os_, min(25, len(os_))):
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(o)
        QtWidgets.QApplication.processEvents()
    Gui.Selection.clearSelection()


def preselect_some():
    os_ = [o for o in objs() if hasattr(o, "Shape")]
    for o in rnd.sample(os_, min(25, len(os_))):
        sub = "Face1" if o.TypeId != "App::Link" and getattr(o.Shape, "Faces", None) else ""
        Gui.Selection.setPreselection(o, sub)
        QtWidgets.QApplication.processEvents()
    Gui.Selection.clearPreselection()


def toggle_all():
    for o in objs():
        if o.ViewObject:
            o.ViewObject.Visibility = not o.ViewObject.Visibility


def move_one():
    cand = [o for o in objs() if hasattr(o, "Placement") and o.TypeId != "PartDesign::Body"]
    if not cand:
        return
    o = cand[len(cand) // 2]
    d = doc()
    d.openTransaction("move")
    o.Placement.Base = o.Placement.Base + App.Vector(5, 0, 0)
    d.commitTransaction()
    d.recompute()


def touch_all():
    for o in objs():
        o.touch()
    doc().recompute()


def edit_sketch():
    sk = [o for o in objs() if o.TypeId == "Sketcher::SketchObject"]
    if not sk:
        return
    Gui.ActiveDocument.setEdit(sk[0].Name)
    for _ in range(10):
        QtWidgets.QApplication.processEvents()
    Gui.ActiveDocument.resetEdit()


def save_as():
    doc().saveAs(os.path.join(OUT, "saved.FCStd"))


def export_step():
    import ImportGui
    ImportGui.export([o for o in objs() if hasattr(o, "Shape")][:300], os.path.join(OUT, "out.step"))


def export_stl():
    import Mesh
    Mesh.export([o for o in objs() if hasattr(o, "Shape")][:300], os.path.join(OUT, "out.stl"))


def close_all():
    for n in list(App.listDocuments()):
        App.closeDocument(n)


def reopen():
    App.openDocument(os.path.join(OUT, "saved.FCStd"))


def workbench_steps():
    names = sorted(n for n in Gui.listWorkbenches() if n not in ("NoneWorkbench",))
    return [("workbench " + n, (lambda n=n: Gui.activateWorkbench(n))) for n in names]


STEPS = [
    ("open", open_model),
    ("fit all", lambda: Gui.runCommand("Std_ViewFitAll")),
    ("view isometric", lambda: Gui.runCommand("Std_ViewIsometric")),
    ("view top", lambda: Gui.runCommand("Std_ViewTop")),
    ("rotate x12", rotate),
    ("preselect x25", preselect_some),
    ("select x25", select_some),
    ("select all", lambda: Gui.runCommand("Std_SelectAll")),
    ("clear selection", Gui.Selection.clearSelection),
    ("wireframe", lambda: Gui.runCommand("Std_DrawStyle", 2)),
    ("as is", lambda: Gui.runCommand("Std_DrawStyle", 0)),
    ("hide all", toggle_all),
    ("show all", toggle_all),
    ("move one", move_one),
    ("undo", lambda: Gui.runCommand("Std_Undo")),
    ("redo", lambda: Gui.runCommand("Std_Redo")),
    ("touch+recompute all", touch_all),
    ("edit sketch", edit_sketch),
    ("save as", save_as),
    ("export STEP", export_step),
    ("export STL", export_stl),
] + workbench_steps() + [
    ("close", close_all),
    ("reopen saved", reopen),
    ("fit all again", lambda: Gui.runCommand("Std_ViewFitAll")),
    ("close again", close_all),
]


# ---- GUI sweep (FH_KIND=gui): every button of every workbench ----
# Not pressed: what quits, restarts, prints, opens a web page, starts an outside solver or a
# macro recording, talks to an AI service, switches to full screen or keeps running on a timer.
SKIP = ("Quit", "Restart", "Close", "Print", "Website", "Forum", "OnlineHelp", "Help", "Donat",
        "Bug", "Handbook", "UserHub", "Addon", "Fullscreen", "DemoMode", "Stereo", "WhatsThis",
        "Solver", "SolverRun", "RunSolver", "Gmsh", "Netgen", "OpenSCAD", "AI", "Macro", "Recent",
        "Std_Workbench", "Python", "Exit", "Elmer", "CalculiX", "Ccx", "Z88", "Mystran", "Debug",
        "Std_TestConsoleOutput", "Std_SendToPythonConsole", "Std_DlgCustomize", "Std_ProjectUtil",
        "Spaceball", "Std_ToggleFreeze", "Std_UserEditMode")
GUI_WB = os.environ.get("FH_WB", "")  # one workbench, or all
pressed = set()


def command_names_of_ui():
    """Commands on the toolbars and in the menus now shown, in their order."""
    mw = Gui.getMainWindow()
    names = []
    for w in mw.findChildren(QtWidgets.QToolBar) + [mw.menuBar()]:
        if not w.isVisible():
            continue
        acts = list(w.actions())
        while acts:
            a = acts.pop(0)
            if a.menu():
                acts.extend(a.menu().actions())
            n = a.objectName()
            if n and n not in names and Gui.Command.get(n) is not None:
                names.append(n)
    return names


def command_names_of_workbench(wb):
    """The workbench's own commands: those on the toolbars it defines (the unified window keeps
    its own toolbars whatever workbench is active, so they are not on screen), then every other
    command of the same modules (the ones only in its menus)."""
    names = []
    try:
        items = Gui.getWorkbench(wb).getToolbarItems()
    except Exception:  # noqa: BLE001
        items = {}
    for cmds in items.values():
        for n in cmds:
            if n and n != "Separator" and n not in names and Gui.Command.get(n) is not None:
                names.append(n)
    prefixes = {n.split("_")[0] for n in names} - {"Std", "Unified", "Start"}
    for n in sorted(Gui.Command.listAll()):
        if n.split("_")[0] in prefixes and n not in names:
            names.append(n)
    return names


def selections():
    """Ways to select before a button, plainest first: nothing, a part, a face, two parts."""
    def pick(*names, sub=""):
        def f():
            Gui.Selection.clearSelection()
            for n in names:
                o = doc() and doc().getObject(n)
                if o:
                    Gui.Selection.addSelection(o, sub) if sub else Gui.Selection.addSelection(o)
        return f
    return [("none", Gui.Selection.clearSelection), ("part", pick("Box0")), ("face", pick("Box0", sub="Face6")),
            ("two parts", pick("Box0", "Cylinder")), ("sketch", pick("Sketch")), ("mesh", pick("Mesh")),
            ("drawing view", pick("View")), ("in sketch", edit_sketch)]


def edit_sketch():
    """The sketch open for editing, nothing selected (the Sketcher's tools act only there)."""
    Gui.Selection.clearSelection()
    gd = Gui.ActiveDocument
    if gd is None or doc() is None or doc().getObject("Sketch") is None:
        return
    if gd.getInEdit() is None:
        gd.setEdit("Sketch")


def tidy():
    """What a button left open is closed, as a user would by Esc or Cancel."""
    for _ in range(3):
        w = QtWidgets.QApplication.activeModalWidget()
        if w is not None:
            w.close()
    try:
        if Gui.Control.activeDialog():
            Gui.Control.closeDialog()
    except Exception:  # noqa: BLE001
        pass
    try:
        if Gui.ActiveDocument and Gui.ActiveDocument.getInEdit():
            Gui.ActiveDocument.resetEdit()
    except Exception:  # noqa: BLE001
        pass
    mw = Gui.getMainWindow()
    for w in QtWidgets.QApplication.topLevelWidgets():
        if w is not mw and w.isVisible() and isinstance(w, QtWidgets.QDialog):
            w.close()
    v = mw.focusWidget() or mw
    for t in (QtCore.QEvent.KeyPress, QtCore.QEvent.KeyRelease):
        QtWidgets.QApplication.postEvent(v, QtGui.QKeyEvent(t, QtCore.Qt.Key_Escape, QtCore.Qt.NoModifier))
    QtWidgets.QApplication.processEvents()


def press(name, select):
    def fn():
        select()
        QtWidgets.QApplication.processEvents()
        Gui.runCommand(name)
    return fn


def plan_workbench(wb):
    """Open the model again in the workbench, then a step for each of its buttons."""
    def fn():
        tidy()
        close_all()
        Gui.activateWorkbench(wb)
        open_model()
        QtWidgets.QApplication.processEvents()
        steps = []
        names = command_names_of_workbench(wb)
        if not GUI_WB or wb == "UnifiedWorkbench":
            names += [n for n in command_names_of_ui() if n not in names]
        for n in names:
            if n in pressed or any(w in n for w in SKIP):
                continue
            pressed.add(n)
            for how, sel in selections():
                if how == "in sketch" and not n.startswith("Sketcher_"):
                    continue
                sel()
                QtWidgets.QApplication.processEvents()
                try:
                    active = Gui.isCommandActive(n)
                except Exception:  # noqa: BLE001
                    active = False
                if active:
                    steps.append(("%s %s [%s]" % (wb, n, how), press(n, sel)))
                    break
            Gui.Selection.clearSelection()
            if Gui.ActiveDocument and Gui.ActiveDocument.getInEdit():
                Gui.ActiveDocument.resetEdit()
        # the steps run right after this one
        here = STEPS.index(current["step"]) + 1
        STEPS[here:here] = steps
    return fn


def gui_steps():
    wbs = [GUI_WB] if GUI_WB else sorted(n for n in Gui.listWorkbenches() if n not in ("NoneWorkbench",))
    return [("plan " + wb, plan_workbench(wb)) for wb in wbs]


current = {"step": None}
if KIND.startswith("gui"):
    AFTER_MS = 700
    STEPS = [("open", open_model)] + gui_steps() + [("close", close_all)]


def gdb_paused(w0, w1):
    """外の見張りが gdb で止めていた時間のうち、[w0, w1] に重なる分（ms）。"""
    total = 0.0
    try:
        with open(os.path.join(OUT, "gdbpause")) as f:
            for ln in f:
                a, d = map(float, ln.split())
                total += max(0.0, min(w1, a + d) - max(w0, a))
    except (OSError, ValueError):
        pass
    return round(total * 1000)


def run(i=0):
    if i >= len(STEPS):
        timer.stop()
        faulthandler.cancel_dump_traceback_later()
        RES.write(json.dumps({"kind": KIND, "step": "_done", "ms": 0}) + "\n")
        RES.close()
        STK.close()
        os._exit(0)
    name, fn = STEPS[i]
    current["step"] = STEPS[i]
    state["gaps"] = []
    set_phase("step: " + name)
    t = time.perf_counter()
    w0 = time.time()
    err = ""
    try:
        fn()
        QtWidgets.QApplication.processEvents()
    except BaseException as e:  # Base.FreeCADAbort is not an Exception
        err = "%s: %s" % (type(e).__name__, e)
        traceback.print_exc()
    ms = round((time.perf_counter() - t) * 1000)
    w1 = time.time()
    state["last"] = time.perf_counter()
    set_phase("after: " + name)
    inside = list(state["gaps"])
    state["gaps"] = []

    def finish():
        paused = gdb_paused(w0, w1)
        rec = {"kind": KIND, "step": name, "ms": max(ms - paused, 0), "gdb_ms": paused, "inside": inside,
               "after": list(state["gaps"]), "modals": list(state["modals"])}
        if err:
            rec["error"] = err
        state["modals"] = []
        RES.write(json.dumps(rec) + "\n")
        RES.flush()
        if KIND.startswith("gui"):
            try:
                tidy()
            except Exception:  # noqa: BLE001
                traceback.print_exc()
        run(i + 1)

    QtCore.QTimer.singleShot(AFTER_MS, finish)


def begin():
    mw = Gui.getMainWindow()
    mw.resize(1500, 950)
    mw.show()
    run()


QtCore.QTimer.singleShot(4000, begin)
