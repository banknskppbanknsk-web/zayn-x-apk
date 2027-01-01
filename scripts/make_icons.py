import os
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent

candidates = [
    REPO_ROOT / "assets" / "icon.png",
    REPO_ROOT / "assets" / "zayn_x_circle.png",
    REPO_ROOT / "www" / "icon.png",
    REPO_ROOT / "www" / "zayn_x_circle.png",
]

src_path = next((p for p in candidates if p.exists()), None)
if src_path is None:
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
        found = list((REPO_ROOT / "assets").glob(ext)) if (REPO_ROOT / "assets").exists() else []
        if found:
            src_path = found[0]
            break

if src_path is None:
    raise FileNotFoundError("ไม่พบไฟล์รูปต้นฉบับใน assets/ หรือ www/")

img = Image.open(src_path).convert("RGBA")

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

print(f"Applied icons from: {src_path}")
