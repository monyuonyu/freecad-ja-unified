# Issue 30043 (GUI, xvfb): DXF import (C++ importer) gives texts the Draft "Scale multiplier" preference,
# so with multiplier 10 the text shows 10x too large. Expected ScaleMultiplier 1 for imported texts.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_30043.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def run():
    try:
        h = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft")
        h.SetBool("dxfUseLegacyImporter", False); h.SetBool("dxfShowDialog", False)
        h.SetBool("dxftext", True); h.SetFloat("DefaultAnnoScaleMultiplier", 10.0)
        res = {}
        for mode in (0, 2):
            h.SetInt("DxfImportMode", mode)
            import importDXF
            d = App.newDocument("M%d" % mode)
            importDXF.insert(os.environ.get("TRIAGE_PILOT", ".") + "/data/30043/FC-text-height-import.dxf", d.Name)
            d.recompute()
            texts = [o for o in d.Objects if hasattr(o, "Proxy") and o.Proxy.__class__.__name__ == "Text"]
            for t in texts:
                v = t.ViewObject
                log("mode", mode, t.Label, "DxfTextHeight", getattr(t, "DxfTextHeight", None),
                    "FontSize", v.FontSize, "ScaleMultiplier", v.ScaleMultiplier)
                res.setdefault(mode, []).append(v.ScaleMultiplier)
        bad = any(abs(m - 1.0) > 1e-9 for ms in res.values() for m in ms)
        if not res:
            log("ERROR: no text objects imported")
        else:
            log("REPRODUCED: imported text has ScaleMultiplier from preferences" if bad else "NOT_REPRODUCED: imported texts have ScaleMultiplier 1")
    except Exception as e:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
