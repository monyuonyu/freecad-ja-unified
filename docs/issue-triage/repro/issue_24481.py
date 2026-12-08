# Issue 24481 (remaining case): setting cell text colour to black via the
# range setter (what the GUI colour picker/Properties dialog call) is lost.
import FreeCAD as App
doc = App.newDocument("t")
sh = doc.addObject("Spreadsheet::Sheet", "Sheet")
sh.set("A1", "x"); sh.set("B1", "y")
doc.recompute()
# A1: never coloured -> set black directly
sh.setForeground("A1", (0.0, 0.0, 0.0, 1.0))
# B1: first red, then black
sh.setForeground("B1", (1.0, 0.0, 0.0, 1.0))
print("B1 after red :", sh.getForeground("B1"))
sh.setForeground("B1", (0.0, 0.0, 0.0, 1.0))
# Background white opaque vs transparent sentinel
sh.setBackground("C1", (1.0, 1.0, 1.0, 0.0))
doc.recompute()
a, b, c = sh.getForeground("A1"), sh.getForeground("B1"), sh.getBackground("C1")
print("A1 fg:", a, " B1 fg:", b, " C1 bg:", c)
if a is None or b is None:
    print("REPRODUCED: explicit black text colour is not kept (getForeground returns None, so the theme colour is used)")
else:
    print("NOT_REPRODUCED: black kept")
