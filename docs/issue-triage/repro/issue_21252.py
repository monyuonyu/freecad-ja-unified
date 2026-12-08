# Issue 21252: a feature expression using `._Body.<prop>` (the container) is not touched /
# recomputed when that Body property changes.
import FreeCAD as App
d = App.newDocument("t")
b = d.addObject("PartDesign::Body", "Body")
b.addProperty("App::PropertyLength", "Width", "Custom"); b.Width = 10
box = b.newObject("PartDesign::AdditiveBox", "Box")
box.setExpression("Width", "._Body.Width")
d.recompute()
w0 = box.Width.Value
b.Width = 25
touched = "Touch" in box.State or box.isTouched() if hasattr(box, "isTouched") else "Touched" in box.State
print("after Body.Width=25: box state", box.State, "needsRecompute", box.mustExecute() if hasattr(box, "mustExecute") else "?")
d.recompute()
w1 = box.Width.Value
print("Box.Width before", w0, "after change+recompute", w1)
# control: naming the Body directly is refused as a cycle (Body depends on its features),
# which is why `._Body` cannot be a normal dependency either.
b2 = d.addObject("PartDesign::Body", "Body2")
b2.addProperty("App::PropertyLength", "Width", "Custom"); b2.Width = 10
box2 = b2.newObject("PartDesign::AdditiveBox", "Box2")
try:
    box2.setExpression("Width", "Body2.Width"); print("control: explicit Body2.Width accepted")
except Exception as e: print("control: explicit Body2.Width refused:", e)
if abs(w1 - 25) > 1e-9: print("REPRODUCED: ._Body expression not re-evaluated after Body property change (Width stays %g)" % w1)
else: print("NOT_REPRODUCED: ._Body expression followed the change")
