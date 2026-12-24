"""Generate LegacyOS icons (terminal motif) in all sizes. Requires Pillow."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SIZES = [16, 32, 48, 64, 128, 192, 256, 512]


def draw(size):
    img = Image.new("RGB", (size, size), (0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size / 512.0
    green, dim = (0, 255, 65), (0, 179, 45)
    d.rounded_rectangle([56*s, 86*s, 456*s, 386*s], radius=18*s,
                        fill=(10, 15, 10), outline=green, width=max(2, int(14*s)))
    try:
        font = ImageFont.truetype("DejaVuSansMono-Bold.ttf", int(72*s))
        small = ImageFont.truetype("DejaVuSansMono-Bold.ttf", int(44*s))
    except OSError:
        font = small = ImageFont.load_default()
    d.text((92*s, 130*s), "C:\\>", font=font, fill=green)
    d.rectangle([268*s, 140*s, 302*s, 198*s], fill=green)
    d.text((92*s, 262*s), "LEGACY_OS", font=small, fill=dim)
    d.rectangle([196*s, 386*s, 316*s, 412*s], fill=green)
    d.rounded_rectangle([126*s, 412*s, 386*s, 434*s], radius=8*s, fill=green)
    return img


def main():
    out = os.path.join(ROOT, "icons")
    os.makedirs(out, exist_ok=True)
    base = draw(512)
    for size in SIZES:
        base.resize((size, size), Image.LANCZOS).save(
            os.path.join(out, "icon-%d.png" % size))
    base.resize((256, 256), Image.LANCZOS).save(os.path.join(out, "favicon.ico"),
                   sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("icons written to", out)


if __name__ == "__main__":
    main()
