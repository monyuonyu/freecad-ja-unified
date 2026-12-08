# Issue 34677 (PR 34821): an open-ended spreadsheet range (A1:|) runs on over an empty cell that only
# has a style, so a Configuration Table fails with "Expects cell ... evaluates to string".
import FreeCAD as App
doc = App.newDocument("OpenRange")
sheet = doc.addObject("Spreadsheet::Sheet", "Spreadsheet")
sheet.set("A1", "Default"); sheet.set("A2", "Tall")
sheet.setStyle("A3", "bold")          # styled but empty
sheet.set("A4", "Wide")
doc.recompute()
try:
    r = sheet.cells["A1:|"]
except Exception as e:
    r = "error: %s" % e
print("A1:| ->", r)
if r == ("Default", "Tall"):
    print("NOT_REPRODUCED: the open range stops at the styled empty cell")
else:
    print("REPRODUCED: the open range runs past the styled empty cell:", r)
