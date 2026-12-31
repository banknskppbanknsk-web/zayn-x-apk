from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
WWW_DIR = ROOT / "www"
RES_DIR = ROOT / "android" / "app" / "src" / "main" / "res"
ASSETS_PUBLIC_DIR = ROOT / "android" / "app" / "src" / "main" / "assets" / "public"

MIPMAP_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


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

    # เผื่อชื่อไฟล์ต่างจาก zayn_x.* หรือพิมพ์ใหญ่-เล็กไม่ตรง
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
    raise FileNotFoundError(f"ไม่พบไฟล์โลโก้ต้นฉบับใน www/ (รูปที่พบใน repo: {existing})")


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


def make_foreground_image(circle_img: Image.Image, size: int) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fg_size = max(1, int(size * 0.72))
    fg_circle = circle_img.resize((fg_size, fg_size), Image.Resampling.LANCZOS)
    offset = (size - fg_size) // 2
    canvas.paste(fg_circle, (offset, offset), fg_circle)
    return canvas


def remove_conflicting_adaptive_xml() -> None:
    for xml_name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        for folder in RES_DIR.glob("mipmap-anydpi*"):
            xml_path = folder / xml_name
            if xml_path.exists():
                xml_path.unlink()
                print(f"Removed conflicting adaptive icon XML: {xml_path}")


def main() -> None:
    src_path = find_source_image()
    print(f"Using source logo: {src_path}")

    if not RES_DIR.exists():
        raise FileNotFoundError(f"ไม่พบโฟลเดอร์ Android res: {RES_DIR}")

    remove_conflicting_adaptive_xml()

    for folder_name, size in MIPMAP_SIZES.items():
        folder = RES_DIR / folder_name
        folder.mkdir(parents=True, exist_ok=True)

        circle_img = make_circle_image(src_path, size)
        fg_img = make_foreground_image(circle_img, size)

        circle_img.save(folder / "ic_launcher.png", format="PNG")
        circle_img.save(folder / "ic_launcher_round.png", format="PNG")
        fg_img.save(folder / "ic_launcher_foreground.png", format="PNG")
        print(f"Generated icons in {folder} ({size}x{size})")

    ASSETS_PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    circle_web = make_circle_image(src_path, 512)
    circle_web.save(ASSETS_PUBLIC_DIR / "zayn_x_circle.png", format="PNG")

    www_circle = WWW_DIR / "zayn_x_circle.png"
    circle_web.save(www_circle, format="PNG")
    print(f"Saved circular web logo: {www_circle}")


if __name__ == "__main__":
    main()
