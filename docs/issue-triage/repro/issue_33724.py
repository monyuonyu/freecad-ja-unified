# Issue 33724: FreeCAD puts the user's ~/.local/lib/pythonX.Y/site-packages on sys.path ahead of its own
# bundled site-packages, so pip packages installed for the system Python (e.g. a different PySide6 or VTK)
# shadow the bundled ones and break startup.
# Starts a child FreeCADCmd with a throwaway HOME that holds a user site-packages with a fake "shiboken6"
# module (a package FreeCAD bundles), and checks whether the child imports the fake one and where the
# user site sits on sys.path relative to the bundled site-packages.
import os, sys, subprocess, tempfile, sysconfig
exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
ver = "python%d.%d" % sys.version_info[:2]
home = tempfile.mkdtemp(prefix="i33724-")
site = os.path.join(home, ".local", "lib", ver, "site-packages")
os.makedirs(os.path.join(site, "shiboken6"))
with open(os.path.join(site, "shiboken6", "__init__.py"), "w") as f:
    f.write("FAKE_FROM_USER_SITE = True\n")
probe = os.path.join(home, "probe.py")
with open(probe, "w") as f:
    f.write(
        "import sys\n"
        "user = [i for i, p in enumerate(sys.path) if '.local' in p]\n"
        "bund = [i for i, p in enumerate(sys.path) if p.rstrip('/').endswith('site-packages') and '.local' not in p]\n"
        "import shiboken6\n"
        "print('CHILD user_site_index', user, 'bundled_site_index', bund, 'fake', getattr(shiboken6, 'FAKE_FROM_USER_SITE', False), 'file', shiboken6.__file__)\n"
    )
env = dict(os.environ, HOME=home)
env.pop("PYTHONNOUSERSITE", None)
r = subprocess.run([exe, probe], env=env, capture_output=True, text=True, timeout=300)
line = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("CHILD")]
print("child rc", r.returncode, line[0] if line else (r.stdout + r.stderr)[-500:])
if line and "fake True" in line[0]:
    print("REPRODUCED: the user site-packages shadows FreeCAD's bundled shiboken6")
elif line and "user_site_index []" not in line[0]:
    print("REPRODUCED(partial): user site-packages is on sys.path but did not shadow the bundled package")
else:
    print("NOT_REPRODUCED: user site-packages is not used")
