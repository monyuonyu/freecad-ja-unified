# Issue 32052: What's This hangs FreeCAD when the network does not answer.
# Help.location_url() called urlopen without a timeout. Point it at a local server that accepts the
# connection but never answers and see whether location_url returns (fallback to English) in time.
import socket, threading, time
import FreeCAD
import Help

srv = socket.socket()
srv.bind(("127.0.0.1", 0))
srv.listen(1)
port = srv.getsockname()[1]
held = []
threading.Thread(target=lambda: held.append(srv.accept()), daemon=True).start()

result = []
def lookup():
    try:
        result.append(Help.location_url("http://127.0.0.1:%d/ja/Std_Box" % port, "https://example.invalid/Std_Box"))
    except Exception as e:
        result.append(e)
t0 = time.time()
th = threading.Thread(target=lookup, daemon=True)
th.start()
th.join(30)
print("after %.1f s:" % (time.time() - t0), result)
if th.is_alive():
    print("REPRODUCED (location_url still waiting after 30 s: the GUI would hang)")
elif result and isinstance(result[0], tuple) and result[0][0] == "https://example.invalid/Std_Box":
    print("NOT_REPRODUCED (gave up and fell back to the English page)")
else:
    print("REPRODUCED (returned, but not the English page: %r)" % (result,))
import os, sys
sys.stdout.flush()
os._exit(0)
