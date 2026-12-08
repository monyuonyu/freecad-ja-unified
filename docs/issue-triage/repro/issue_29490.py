# Issue 29490: with the default "Standard (mm, kg, s)" unit schema a TechDraw tolerance of 0.05 mm is
# turned into 50 um and printed as "50" when units are hidden, i.e. the drawing reads "10 ± 50".
# Make a 10 mm box, a view and a distance dimension with an equal tolerance of 0.05 mm, and read the
# dimension text (getText) with units hidden and shown.
import FreeCAD, os
from PySide import QtCore
doc = FreeCAD.newDocument("td")
box = doc.addObject("Part::Box", "Box")
page = doc.addObject("TechDraw::DrawPage", "Page")
tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
tpl.Template = os.path.join(FreeCAD.getResourceDir(), "Mod", "TechDraw", "Templates", "ISO", "A4_Landscape_blank.svg")
page.Template = tpl
view = doc.addObject("TechDraw::DrawViewPart", "View")
page.addView(view)
view.Source = [box]
doc.recompute()
loop = QtCore.QEventLoop(); t = QtCore.QTimer(); t.setSingleShot(True); t.timeout.connect(loop.quit); t.start(4000); loop.exec_()
dim = doc.addObject("TechDraw::DrawViewDimension", "Dim")
page.addView(dim)
dim.Type = "Distance"
dim.MeasureType = "Projected"
dim.References2D = [(view, "Edge0")]
dim.OverTolerance = 0.05
dim.EqualTolerance = True
FreeCAD.Units.setSchema(0)
doc.recompute()
print("schema", FreeCAD.Units.getSchema(), "raw", dim.getRawValue(), "FormatSpec", dim.FormatSpec, "tol spec", dim.FormatSpecOverTolerance)
dim.ShowUnits = False
doc.recompute()
hidden = dim.getText()
dim.ShowUnits = True
doc.recompute()
shown = dim.getText()
print("units hidden:", repr(hidden))
print("units shown:", repr(shown))
print("REPRODUCED (tolerance printed as 50)" if "50" in hidden.split("±")[-1] else "NOT_REPRODUCED")
