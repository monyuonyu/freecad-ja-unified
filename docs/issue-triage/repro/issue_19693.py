# PR 19693: GroupExtension::removeObjectsFromDocument loops forever when it is called during a
# recompute and the group's children are still pending recompute (Document::removeObject only
# queues them in pendingRemove, so the group never empties).
# Check: the PR's regression test, with a forked watcher process; no return within 15 s = hang.
import os, sys, time
import FreeCAD as App

# The loop runs in C++ with the GIL held, so a Python thread cannot watch it: fork a watcher.
parent = os.getpid()
watcher = os.fork()
if watcher == 0:
    time.sleep(15)
    try:
        os.kill(parent, 0)
    except OSError:
        os._exit(0)
    # write straight to fd 1/2: FreeCADCmd's redirected sys.stdout is not flushed in the child
    msg = b"REPRODUCED: removeObjectsFromDocument during recompute did not return in 15 s (infinite loop)\n"
    os.write(1, msg); os.write(2, msg)
    os.kill(parent, 9)
    os._exit(0)

doc = App.newDocument("pr19693")
class GroupRemover:
    def execute(self, obj):
        obj.Document.Group.removeObjectsFromDocument()
class NoOp:
    def execute(self, obj):
        pass
remover = doc.addObject("App::FeaturePython", "Remover"); remover.Proxy = GroupRemover()
group = doc.addObject("App::DocumentObjectGroup", "Group")
names = []
for n in ("Child1", "Child2"):
    c = doc.addObject("App::FeaturePython", n); c.Proxy = NoOp()
    c.addProperty("App::PropertyLink", "Dependency"); c.Dependency = remover
    group.addObject(c); c.touch(); names.append(c.Name)
remover.touch()
doc.recompute()
left = [n for n in names if doc.getObject(n)]
print("children left after recompute:", left, "group:", [o.Name for o in group.Group])
if left:
    print("REPRODUCED: returned but children were not removed")
else:
    print("NOT_REPRODUCED: recompute returned and the children are gone")
sys.stdout.flush()
os.kill(watcher, 9)
os._exit(0)
