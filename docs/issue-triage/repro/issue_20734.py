# Issue 20734: "Time stamp changed on link" is reported as a warning when the linked file was
# only saved again. After the fix it is a plain message.
# A child process opens the linking file with plain messages switched off: if the note is
# still printed, it went out as a warning.
import FreeCAD as App, os, subprocess, sys, tempfile, time
if os.environ.get("I20734_DIR"):
    d = os.environ["I20734_DIR"]
    App.Console.SetStatus("Console", "Msg", False)
    App.Console.SetStatus("Console", "Log", False)
    App.openDocument(d + "/B.FCStd")
    sys.stdout.flush()
    os._exit(0)
d = tempfile.mkdtemp()
a = App.newDocument("A")
box = a.addObject("Part::Box", "Box")
a.recompute()
a.saveAs(d + "/A.FCStd")
b = App.newDocument("B")
b.saveAs(d + "/B.FCStd")
link = b.addObject("App::Link", "Link")
link.LinkedObject = box
b.recompute()
b.save()
App.closeDocument("B")
time.sleep(1.1)
box.Length = 20
a.recompute()
a.save()
App.closeDocument("A")
exe = os.environ.get("FREECADCMD", "FreeCADCmd")
r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I20734_DIR=d),
                   capture_output=True, text=True, timeout=300)
out = r.stdout + r.stderr
if "Time stamp changed" in out:
    print("REPRODUCED: the time stamp note is shown with plain messages off, so it is a warning")
else:
    print("NOT_REPRODUCED: the time stamp note is a plain message (hidden with messages off)")
