# Issue 33914: STEP export writes non-ASCII labels (e.g. Japanese part names) as raw UTF-8 instead of
# the ISO 10303-21 \X2\...\X0\ escapes; strict AP214 readers fail. A comment there also says that in
# a non-English UI the STEP export silently goes to "Import" instead of "ImportGui" (no colors, no
# AP dialog) because the module change is lost when the export types are retranslated (PR 33922).
# Check (GUI): export a box labelled in Japanese with ImportGui and look for raw non-ASCII bytes.
# (The module part is judged from the code: FreeCAD.getExportType() did not list the STEP filters here,
# so the before/after lines below print empty lists and are informational only.)
import os, tempfile, FreeCAD, FreeCADGui, Part
import sys, traceback
from PySide import QtWidgets, QtCore
def print(*a, **k):
    sys.__stdout__.write(' '.join(str(x) for x in a) + '\n'); sys.__stdout__.flush()
def step_modules():
    return sorted(set((f, m) for f, m in FreeCAD.getExportType().items() if "*.step" in f or "*.stp" in f))
def run():
    try:
        print("locale at start:", FreeCADGui.getLocale())
        before = step_modules(); print("STEP export before:", before)
        FreeCADGui.setLocale("Japanese"); QtWidgets.QApplication.processEvents()
        after = step_modules(); print("STEP export after setLocale(Japanese):", after)
        doc = FreeCAD.newDocument("t")
        o = doc.addObject("Part::Box", "Box"); o.Label = "部品ボックス"; doc.recompute()
        fn = os.path.join(tempfile.mkdtemp(), "t.step")
        import ImportGui; ImportGui.export([o], fn)
        raw = open(fn, "rb").read()
        nonascii = sum(1 for c in raw if c > 127)
        lines = [l for l in raw.split(b"\n") if any(c > 127 for c in l)][:2]
        print("non-ASCII bytes in STEP: %d; escaped \\X2\\ present: %s; e.g. %r" % (nonascii, b"\\X2\\" in raw, lines))
        if nonascii:
            print("REPRODUCED: %d raw non-ASCII bytes in the STEP file" % nonascii)
        else:
            print("NOT_REPRODUCED: the Japanese label is written with \\X2\\ escapes, no raw non-ASCII bytes")
    except Exception:
        print(traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(0, run)
