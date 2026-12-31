import glob, os
from PIL import Image, ImageDraw

p = "www/zayn_x.png"
if os.path.exists(p):
    src = Image.open(p).convert("RGBA")
    s = 192
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s, s), fill=255)
    img = src.resize((s, s), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    out.paste(img, (0, 0), m)
    for d in glob.glob("android/app/src/main/res/mipmap-*"):
        out.save(os.path.join(d, "ic_launcher.png"))
        out.save(os.path.join(d, "ic_launcher_round.png"))
