"""python3 frames.py <prefix> <out_dir> A B C ...  -> grab a frame at 45% of each section video, crop off burned subtitles"""
import sys, subprocess, os
from PIL import Image
pre, d = sys.argv[1], sys.argv[2]
for sec in sys.argv[3:]:
    f = os.path.join(d, sec + ".mp4")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(dur * .45), "-i", f, "-frames:v", "1", "-y", "/tmp/_fr.png"], check=True)
    im = Image.open("/tmp/_fr.png").convert("RGB"); w, h = im.size
    im = im.crop((0, 0, w, int(h * .80))); im.thumbnail((1200, 1200)); im.save(f"src/img/{pre}-{sec}.webp", quality=80)
print("ok", pre)
