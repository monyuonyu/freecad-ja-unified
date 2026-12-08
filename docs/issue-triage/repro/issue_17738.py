# Issue 17738: dead keys (^ ` ~ ...) cannot be typed in the AppImage build.
# Checks whether the libxkbcommon bundled in our AppImage can load a Compose table
# (needed by Qt's compose input context to turn dead keys into characters) in the
# environment the AppImage's AppRun sets up.
# Run with plain python3 (no FreeCAD needed):
#   python3 issue_17738.py [squashfs-root] [AppRun to test]
# The AppRun defaults to the one in squashfs-root (the released one); pass
# package/bundle/linux/AppDir/AppRun of the source tree to test a fix.
import os, shutil, subprocess, sys, tempfile

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/opt/freecad-ja-current/squashfs-root"))
apprun = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "AppRun"))

CHECK = r'''
import ctypes, os, sys
lib = ctypes.CDLL(os.path.join(os.environ["PREFIX"], "lib/libxkbcommon.so.0"))
lib.xkb_context_new.restype = ctypes.c_void_p
lib.xkb_compose_table_new_from_locale.restype = ctypes.c_void_p
lib.xkb_compose_table_new_from_locale.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
ctx = lib.xkb_context_new(0)
print("LOADED" if lib.xkb_compose_table_new_from_locale(ctx, b"de_DE.UTF-8", 0) else "FAILED")
'''

# An AppDir made of the AppRun under test and the bundle's usr/ (AppRun finds usr/ next to itself).
tmp = tempfile.mkdtemp()
try:
    shutil.copy(apprun, os.path.join(tmp, "AppRun"))
    os.chmod(os.path.join(tmp, "AppRun"), 0o755)
    os.symlink(os.path.join(root, "usr"), os.path.join(tmp, "usr"))
    script = os.path.join(tmp, "check.py")
    open(script, "w").write(CHECK)
    env = dict(os.environ)
    env.pop("XLOCALEDIR", None)
    out = subprocess.run([os.path.join(tmp, "AppRun"), "python", "-I", script],
                         env=env, capture_output=True, text=True, timeout=60).stdout
finally:
    shutil.rmtree(tmp)

print("AppRun:", apprun, "->", out.strip())
if "FAILED" in out:
    print("REPRODUCED: in the AppRun environment the bundled libxkbcommon finds no Compose table, so dead keys are dropped")
elif "LOADED" in out:
    print("NOT_REPRODUCED: compose table loads")
else:
    print("NOT_REPRODUCED (inconclusive): the check did not run")
