# Issue 17738: dead keys (^ ` ~ ...) cannot be typed in the AppImage build.
# Check whether the libxkbcommon bundled in our AppImage can load a Compose table
# (needed by Qt's compose input context to turn dead keys into characters).
# Run with plain python3 (no FreeCAD needed):  python3 issue_17738.py [squashfs-root]
import ctypes, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/opt/freecad-ja-current/squashfs-root")
lib = ctypes.CDLL(os.path.join(root, "usr/lib/libxkbcommon.so.0"))
lib.xkb_context_new.restype = ctypes.c_void_p
lib.xkb_compose_table_new_from_locale.restype = ctypes.c_void_p
lib.xkb_compose_table_new_from_locale.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
def try_load(env):
    for k in ("XLOCALEDIR",): os.environ.pop(k, None)
    os.environ.update(env)
    ctx = lib.xkb_context_new(0)
    t = lib.xkb_compose_table_new_from_locale(ctx, b"de_DE.UTF-8", 0)
    return bool(t)
default = try_load({})
fixed = try_load({"XLOCALEDIR": os.path.join(root, "usr/share/X11/locale")})
print("compose table, AppRun as shipped:", default, " with XLOCALEDIR set to the bundled dir:", fixed)
if not default and fixed:
    print("REPRODUCED: bundled libxkbcommon looks for Compose files in the CI build path, so dead keys are dropped; setting XLOCALEDIR fixes it")
elif default:
    print("NOT_REPRODUCED: compose table loads")
else:
    print("NOT_REPRODUCED (inconclusive): compose table fails even with XLOCALEDIR")
