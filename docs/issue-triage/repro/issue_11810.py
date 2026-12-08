# Issue 11810: expression "base^(dimensionless quantity expression)" fails ("first arg must be quantity"
# or unit errors) even when the exponent is made unit-less, e.g. e^(2.3*Box.Width/1mm)
import FreeCAD
doc = FreeCAD.newDocument("e")
b = doc.addObject("Part::Box", "Box")
b.Width = 1
c = doc.addObject("Part::Box", "C")
tests = ["1mm * e^(0.5*Box.Width/1mm)", "1mm * 2^(Box.Width/1mm)", "1mm * e^(0.5)", "1mm * pow(e; 0.5*Box.Width/1mm)"]
fails = []
for t in tests:
    try:
        c.setExpression("Length", t)
        doc.recompute()
        st = c.getStatusString()
        print(repr(t), "->", c.Length, st)
        if not c.isValid():
            fails.append(t)
    except Exception as ex:
        print(repr(t), "-> exception", ex)
        fails.append(t)
    c.setExpression("Length", None)
print("REPRODUCED %r" % fails if fails else "NOT_REPRODUCED")
