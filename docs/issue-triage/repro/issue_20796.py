# Issue 20796: STEP export of an assembly whose sub-assemblies are App::Links does not carry the Link names
# Builds a sub-assembly (App::Part labelled "Assembly" holding a box), links it twice into a top App::Part
# with Labels "LeftUnit"/"RightUnit", exports the top part with Import.export and reads the STEP text:
# PRODUCT entities (shared definitions) and NEXT_ASSEMBLY_USAGE_OCCURRENCE (instance names).
# Reproduced = the Link labels appear nowhere in the STEP file.
import FreeCAD as App, Import, Part, os, re, sys, tempfile
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.newDocument("t20796")
sub = doc.addObject("App::Part", "Assembly")
sub.Label = "Assembly"
box = doc.addObject("Part::Box", "Box")
sub.addObject(box)
top = doc.addObject("App::Part", "Top")
top.Label = "Top"
names = []
for i, lab in enumerate(("LeftUnit", "RightUnit")):
    lk = doc.addObject("App::Link", "Link%d" % i)
    lk.LinkedObject = sub
    lk.Label = lab
    lk.Placement.Base = App.Vector(30 * i, 0, 0)
    top.addObject(lk)
    names.append(lab)
doc.recompute()
p = os.path.join(tempfile.mkdtemp(), "a.step")
Import.export([top], p)
txt = open(p, encoding="latin-1").read()
prods = re.findall(r"PRODUCT\('([^']*)'", txt)
nauo = re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('[^']*','([^']*)'", txt)
P("PRODUCT names", prods)
P("NAUO (instance) names", nauo)
found = [n for n in names if n in txt]
P("Link labels found in file:", found)
d2 = App.newDocument("re20796")
Import.insert(p, d2.Name)
P("reimported labels", sorted(o.Label for o in d2.Objects))
if not found:
    P("REPRODUCED (the Link labels are not written anywhere in the STEP file)")
elif all(n in nauo for n in names):
    P("NOT_REPRODUCED (the Link labels are written as the instance names (NAUO); the shared PRODUCT keeps the linked object's name)")
else:
    P("NOT_REPRODUCED (Link labels present in the file:", found, ")")
