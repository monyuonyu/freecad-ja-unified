# Issue 32023: an SSL (or connection) failure while What's This looks up a help page is not caught.
# Help.location_url() caught only urllib.error.HTTPError. Make urlopen fail the way a broken
# certificate does and see whether location_url falls back to the English page.
import ssl, urllib.error, urllib.request
import FreeCAD
import Help

def failing(*args, **kwargs):
    raise urllib.error.URLError(ssl.SSLError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed"))

urllib.request.urlopen = failing
try:
    res = Help.location_url("https://example.invalid/ja/Std_Box", "https://example.invalid/Std_Box")
    print("location_url returned", res)
    ok = res[0] == "https://example.invalid/Std_Box"
    print("NOT_REPRODUCED (fell back to the English page)" if ok else "REPRODUCED (unexpected result %r)" % (res,))
except Exception as e:
    print("REPRODUCED (the error escaped: %s: %s)" % (type(e).__name__, e))
