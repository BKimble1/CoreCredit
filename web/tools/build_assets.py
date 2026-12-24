#!/usr/bin/env python3
"""Derive the website's images from the app captures already committed at the repository root.

    python3 web/tools/build_assets.py

Every picture on corecredit.idlery.com is a crop of a real capture of the shipping app, or the
shipping app icon. A crop is the only edit made: nothing is redrawn, retouched or rearranged, and
no picture is ever enlarged past the size it was captured at.

The captures were taken minutes apart, so their totals differ. The crops below are chosen so that
no two of them disagree on the page: the phone dashboard shows the only running total.

Files in web/src/assets/ are served as immutable for a year. If a crop changes, give it a new
name here and in the page.
"""

import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "web", "src", "assets")
FONT = os.path.join(OUT, "manrope-latin-wght.woff2")
ICON = os.path.join(ROOT, "CoreCredit", "Resources", "Assets.xcassets",
                    "AppIcon.appiconset", "AppIcon.png")

BLUE = (0, 83, 253)
APP_BACKGROUND = (232, 236, 248)

DASHBOARD = ("Dashboard.png", (16, 178, 930, 1561))

# capture, crop box, output name, output widths. The last width is the size of the crop itself.
SHOTS = [
    # Below the status bar, inside the scroll bar, down to the first divider in the list.
    DASHBOARD + ("dashboard", (560, 914)),
    # The iPad screen, down to a divider in the list.
    ("IMG_0313.PNG", (0, 0, 2360, 1301), "ipad-cores", (1180, 1770, 2360)),
    # One credited core and one returned core that is still owed, for phones.
    ("Cores.png", (39, 1134, 905, 1604), "cores-rows", (560, 866)),
    # The Money card of one core whose credit came back short.
    ("image5.png", (49, 900, 1121, 1706), "money", (640, 1072)),
    # The camera view, just inside its rounded corners.
    ("lefttiltedphone.PNG", (88, 704, 859, 1314), "scan", (560, 771)),
]


def build_shots():
    written = []
    for source, box, name, widths in SHOTS:
        crop = Image.open(os.path.join(ROOT, source)).convert("RGB").crop(box)
        for width in widths:
            im = crop
            if width != crop.width:
                im = crop.resize((width, round(crop.height * width / crop.width)), Image.LANCZOS)
            for ext, options in (("avif", {"quality": 72, "speed": 3}),
                                 ("webp", {"quality": 88, "method": 6})):
                written.append("%s-%d.%s" % (name, width, ext))
                im.save(os.path.join(OUT, written[-1]), **options)
    return written


def build_icons():
    """The app icon, masked with the corner radius iOS uses."""
    written = []
    for size in (32, 180):
        square = Image.open(ICON).convert("RGB").resize((size, size), Image.LANCZOS)
        icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        icon.paste(square, (0, 0), rounded_mask((size, size), round(size * 0.2237)))
        written.append("icon-%d.png" % size)
        icon.save(os.path.join(OUT, written[-1]), optimize=True)
    return written


def rounded_mask(size, radius):
    # Drawn at 4x and reduced, because a rounded rectangle drawn straight at 32px is jagged.
    mask = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, mask.width - 1, mask.height - 1), radius=radius * 4, fill=255)
    return mask.resize(size, Image.LANCZOS)


def build_og():
    """The 1200x630 share picture: the headline and the dashboard, on the app's blue."""
    card = Image.new("RGB", (1200, 630), BLUE)
    source, box = DASHBOARD
    shot = Image.open(os.path.join(ROOT, source)).convert("RGB").crop(box)
    shot = shot.resize((484, round(shot.height * 484 / shot.width)), Image.LANCZOS)
    # The same side margin the home page gives it, for the same reason. See .hero picture.
    screen = Image.new("RGB", (500, shot.height), APP_BACKGROUND)
    screen.paste(shot, (8, 0))
    card.paste(screen, (636, 64), rounded_mask(screen.size, 26))

    draw = ImageDraw.Draw(card)

    def text(x, y, line, size, weight, tracking):
        font = ImageFont.truetype(FONT, size)
        font.set_variation_by_axes([weight])
        for i, letter in enumerate(line):
            draw.text((x, y), letter, font=font, fill="white")
            # Measured as a pair, so kerning survives letter by letter drawing.
            x += font.getlength(line[i:i + 2]) - font.getlength(line[i + 1:i + 2]) + tracking * size

    text(64, 56, "CoreCredit", 40, 750, -0.04)
    for i, line in enumerate(("Know what", "you\u2019re owed.")):
        text(64, 398 + i * 86, line, 86, 750, -0.04)

    card.save(os.path.join(OUT, "share-2.png"), optimize=True)
    return ["share-2.png"]


def main():
    print("wrote into web/src/assets/:")
    for name in build_shots() + build_icons() + build_og():
        path = os.path.join(OUT, name)
        with Image.open(path) as im:
            print("  %-22s %-10s %7.1f KB" % (name, "%dx%d" % im.size, os.path.getsize(path) / 1024.0))


if __name__ == "__main__":
    main()
