import os
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent

candidates = [
    REPO_ROOT / "assets" / "icon.png",
    REPO_ROOT / "assets" / "zayn_x_circle.png",
    REPO_ROOT / "assets" / "IMG_6096.png",
    REPO_ROOT / "www" / "icon.png",
    REPO_ROOT / "www" / "zayn_x_circle.png",
]

src_path = next((p for p in candidates if p.exists()), None)

if src_path is None:
    skip_dirs = {".git", "node_modules", "cap-android", "android", ".github"}
    exts = (".png", ".jpg", ".jpeg", ".webp")
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for name in sorted(files):
            if name.lower().endswith(exts):
                src_path = Path(root) / name
                break
        if src_path is not None:
            break

if src_path is not None:
    img = Image.open(src_path).convert("RGBA")
else:
    img = Image.new("RGBA", (512, 512), (20, 20, 24, 255))
    draw = ImageDraw.Draw(img)
    draw.ellipse((32, 32, 480, 480), fill=(239, 68, 68, 255))

res_dir = Path(os.environ.get("ZAYN_RES_DIR", "cap-android/android/app/src/main/res"))
www_dir = Path(os.environ.get("ZAYN_WWW_DIR", "cap-android/www"))
assets_dir = Path(os.environ.get("ZAYN_ASSETS_DIR", "cap-android/android/app/src/main/assets/public"))

mipmap_sizes = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

for folder, size in mipmap_sizes.items():
    out_dir = res_dir / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    resized = img.resize((size, size), Image.Resampling.LANCZOS)
    resized.save(out_dir / "ic_launcher.png")
    resized.save(out_dir / "ic_launcher_round.png")
    resized.save(out_dir / "ic_launcher_foreground.png")

for target in (www_dir, assets_dir):
    target.mkdir(parents=True, exist_ok=True)
    img.resize((512, 512), Image.Resampling.LANCZOS).save(target / "icon.png")

print(f"Applied icons from: {src_path or 'fallback-badge'}")
