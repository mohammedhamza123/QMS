"""يرسم شعار دورك بأحجام أيقونة أندرويد وiOS."""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "mobile" / "android" / "app" / "src" / "main" / "res"
IOS = ROOT / "mobile" / "ios" / "Runner" / "Assets.xcassets" / "AppIcon.appiconset"

TEAL = (15, 76, 92, 255)
GOLD = (242, 165, 65, 255)
WHITE = (255, 255, 255, 255)
WHITE_SOFT = (255, 255, 255, 153)
WHITE_LINE = (255, 255, 255, 89)

ANDROID_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}


def draw_mark(size: int) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    scale = size / 64
    radius = 16 * scale
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=TEAL)
    _circle(draw, 46 * scale, 30 * scale, 9 * scale, GOLD)
    _circle(draw, 26 * scale, 30 * scale, 6.5 * scale, WHITE)
    _circle(draw, 11 * scale, 30 * scale, 4.5 * scale, WHITE_SOFT)
    bar = (10 * scale, 46 * scale, 54 * scale, 50 * scale)
    draw.rounded_rectangle(bar, radius=2 * scale, fill=WHITE_LINE)
    return image


def _circle(draw: ImageDraw.ImageDraw, x: float, y: float, radius: float, color: tuple) -> None:
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)


def ios_size(name: str) -> int | None:
    if not name.startswith("Icon-App-") or not name.endswith(".png"):
        return None
    body = name.removeprefix("Icon-App-").removesuffix(".png")
    base, scale = body.split("@")
    width = float(base.split("x")[0])
    factor = int(scale.removesuffix("x"))
    return round(width * factor)


def main() -> None:
    for folder, size in ANDROID_SIZES.items():
        target = ANDROID / folder / "ic_launcher.png"
        draw_mark(size).save(target)
        print(target, size)
    for path in IOS.glob("Icon-App-*.png"):
        size = ios_size(path.name)
        if size is None:
            continue
        draw_mark(size).save(path)
        print(path.name, size)


if __name__ == "__main__":
    main()
