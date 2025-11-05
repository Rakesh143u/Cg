from steg.core import encode_image, decode_image
import sys, os

if len(sys.argv) < 2:
    print("Usage: python debug_steg.py /path/to/input.png")
    sys.exit(1)

inp = sys.argv[1]
out = os.path.join(os.path.dirname(inp), "debug_stego.png")
msg = b"Hello-TEST"
pw = "s3cr€t"   # change to the password you used in the UI

print("Encoding ->", out, "password:", pw)
encode_image(inp, out, msg, password=pw)

print("Decoding with correct password...")
print(decode_image(out, password=pw))

print("Decoding with wrong password (should raise or give mismatch)...")
try:
    print(decode_image(out, password="wrongpass"))
except Exception as e:
    print("Error (as expected):", e)