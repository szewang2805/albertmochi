"""python3 imgs.py <prefix> <src_dir> s1 s3 ... [--thumb path]  -> src/img/<prefix>-sN.webp"""
import sys, os
from PIL import Image
pre, d = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
if "--thumb" in args:
    i = args.index("--thumb"); t = args[i + 1]; args = args[:i] + args[i + 2:]
    Image.open(t).convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"src/img/{pre}-thumb.jpg", quality=84)
for s in args:
    p = os.path.join(d, s if "." in s else s + ".jpg")
    im = Image.open(p).convert("RGB"); im.thumbnail((1200, 1200)); im.save(f"src/img/{pre}-{os.path.splitext(os.path.basename(s))[0]}.webp", quality=80)
print("ok", pre)
