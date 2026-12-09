# Issue 15948: spreadsheet configuration table: when the option strings change (they are formatted from
# values), the selected option resets to the first one, because selection is kept by string, not index.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/15948/Unnamed.FCStd")
sh = doc.Spreadsheet
sh.touch(); doc.recompute()
print("options:", sh.getEnumerationsOfProperty("ABC"), "value:", sh.ABC)
opts = sh.getEnumerationsOfProperty("ABC")
sh.ABC = opts[1]; doc.recompute()
print("selected:", sh.ABC, "index", sh.getEnumerationsOfProperty("ABC").index(sh.ABC), "B2 =", sh.B2)
sh.set("D2", "=7 mm"); doc.recompute()
print("after 1 recompute: options", sh.getEnumerationsOfProperty("ABC"), "value", sh.ABC, "A3", sh.A3, "touched", sh.State)
stale = sh.getEnumerationsOfProperty("ABC")[0] != sh.A3
for i in range(3):
    sh.touch(); doc.recompute()
    print("after extra recompute %d: options" % (i + 1), sh.getEnumerationsOfProperty("ABC"), "value", sh.ABC)
opts2 = sh.getEnumerationsOfProperty("ABC")
idx = opts2.index(sh.ABC) if sh.ABC in opts2 else None
print("after D2 change options:", opts2, "value:", sh.ABC, "index", idx, "B2 =", sh.B2)
if stale: print("NOTE: options were stale after the first recompute (option text != A3)")
if idx != 1: print("REPRODUCED: selection moved from index 1 to %s after option text changed" % idx)
else: print("NOT_REPRODUCED")
