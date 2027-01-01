import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
WWW_DIR = Path(os.environ.get("ZAYN_WWW_DIR", ROOT / "www"))
RES_DIR = Path(os.environ.get("ZAYN_RES_DIR", ROOT / "android" / "app" / "src" / "main" / "res"))
ASSETS_PUBLIC_DIR = Path(
    os.environ.get("ZAYN_ASSETS_DIR", ROOT / "android" / "app" / "src" / "main" / "assets" / "public")
)

MIPMAP_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
ICON_BG = (9, 9, 11, 255)  # #09090b เข้ากับธีม ZAYN X


def find_source_image() -> Path:
    candidates = [
        WWW_DIR / "zayn_x.png",
        WWW_DIR / "zayn_x.jpg",
        WWW_DIR / "zayn_x.jpeg",
        WWW_DIR / "zayn_x.webp",
    ]
    for p in candidates:
        if p.exists():
            return p

    if WWW_DIR.exists():
        files = [
            p for p in WWW_DIR.rglob("*")
            if p.is_file()
            and p.suffix.lower() in IMAGE_EXTS
            and "circle" not in p.stem.lower()
        ]
        files.sort(key=lambda p: (0 if "zayn" in p.stem.lower() else 1, p.name.lower()))
        if files:
            return files[0]

    existing = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    raise FileNotFoundError(f"ไม่พบไฟล์โลโก้ต้นฉบับใน {WWW_DIR} (รูปที่พบใน repo: {existing})")


def make_padded_icon(src_path: Path, size: int, scale_ratio: float = 0.78) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), ICON_BG)
    img = Image.open(src_path).convert("RGBA")

    inner_size = max(1, int(size * scale_ratio))
    fitted = ImageOps.contain(img, (inner_size, inner_size), method=Image.Resampling.LANCZOS)

    offset = ((size - fitted.width) // 2, (size - fitted.height) // 2)
    canvas.paste(fitted, offset, fitted)
    return canvas


def make_circle_image(src_path: Path, size: int, scale: int = 4) -> Image.Image:
    high_size = size * scale
    img = Image.open(src_path).convert("RGBA")
    fitted = ImageOps.fit(img, (high_size, high_size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    mask = Image.new("L", (high_size, high_size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, high_size - 1, high_size - 1), fill=255)

    circle = Image.new("RGBA", (high_size, high_size), (0, 0, 0, 0))
    circle.paste(fitted, (0, 0), mask)
    return circle.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    src_path = find_source_image()
    print(f"Using source logo: {src_path}")

    if not RES_DIR.exists():
        raise FileNotFoundError(f"ไม่พบโฟลเดอร์ Android res: {RES_DIR}")

    for folder_name, size in MIPMAP_SIZES.items():
        folder = RES_DIR / folder_name
        folder.mkdir(parents=True, exist_ok=True)

        icon_img = make_padded_icon(src_path, size, scale_ratio=0.78)
        icon_img.save(folder / "ic_launcher.png", format="PNG")
        icon_img.save(folder / "ic_launcher_round.png", format="PNG")
        icon_img.save(folder / "ic_launcher_foreground.png", format="PNG")
        print(f"Generated padded launcher icons in {folder} ({size}x{size})")

    circle_web = make_circle_image(src_path, 512)

    WWW_DIR.mkdir(parents=True, exist_ok=True)
    www_circle = WWW_DIR / "zayn_x_circle.png"
    circle_web.save(www_circle, format="PNG")
    print(f"Saved circular web logo: {www_circle}")

    ASSETS_PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    assets_circle = ASSETS_PUBLIC_DIR / "zayn_x_circle.png"
    circle_web.save(assets_circle, format="PNG")
    print(f"Saved assets web logo: {assets_circle}")


if __name__ == "__main__":
    main()
