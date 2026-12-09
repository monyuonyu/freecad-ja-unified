# Issue 22342: opening a 1.0 file migrates Origin -> new App::Origin and produces duplicate labels
import os
import FreeCAD as App
doc=App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/22342/body.FCStd')
labs=[o.Label for o in doc.Objects]
print([(o.Name,o.TypeId,o.Label) for o in doc.Objects])
dups=sorted(set(l for l in labs if labs.count(l)>1))
dupNames=App.ParamGet("User parameter:BaseApp/Preferences/Document").GetBool("DuplicateLabels",False)
print("DuplicateLabels pref:",dupNames)
if dups:
    print("REPRODUCED: duplicate labels after opening:", dups)
else:
    print("NOT_REPRODUCED: all labels unique")
