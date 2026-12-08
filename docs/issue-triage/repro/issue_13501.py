# Issue 13501: deleting a Link with LinkCopyOnChange=Owned also deletes an unrelated object that is only
# referenced by an expression on the (copied) linked object's non-CopyOnChange property.
import FreeCAD as App, os, tempfile
d = tempfile.mkdtemp()
a = App.newDocument("problem_part")
pp = a.addObject("App::Part", "ProblemPart")
pp.addProperty("App::PropertyFloat", "NonCopiedProp")
pp.addProperty("App::PropertyFloat", "CopiedProp")
pp.setPropertyStatus("CopiedProp", "CopyOnChange")
a.saveAs(os.path.join(d, "problem-part.FCStd"))
b = App.newDocument("assembly")
sac = b.addObject("App::Part", "SacrificialPart")
b.saveAs(os.path.join(d, "assembly.FCStd"))
link = b.addObject("App::Link", "Link")
link.LinkedObject = pp
b.recompute()
print("LinkCopyOnChange enums", link.getEnumerationsOfProperty("LinkCopyOnChange"))
link.LinkCopyOnChange = "Owned"
b.recompute()
target = link.LinkedObject
print("linked after Owned:", target.Document.Name, target.Name)
try:
    target.setExpression("NonCopiedProp", "<<SacrificialPart>>.Placement.Base.x")
except Exception as e:
    print("setExpression on linked:", e)
try:
    link.setExpression("NonCopiedProp", "<<SacrificialPart>>.Placement.Base.x")
    print("expression set on link itself")
except Exception as e:
    print("setExpression on link:", e)
b.recompute()
# change the CopyOnChange property afterwards, as a user editing the link would (re-copies the linked object)
link.LinkedObject.CopiedProp = 5.0
b.recompute()
print("CopyOnChangeGroup elements:", [o.Name for o in b.getObject("CopyOnChangeGroup").ElementList] if b.getObject("CopyOnChangeGroup") else None)
print("before delete:", [o.Name for o in b.Objects])
b.removeObject("Link")
names = [o.Name for o in b.Objects]
print("after delete:", names)
print("REPRODUCED (SacrificialPart deleted with the link)" if "SacrificialPart" not in names else "NOT_REPRODUCED")
