#!/usr/bin/env python3
"""Derive the website's images from the app captures already committed at the repository root.

    python3 web/tools/build_assets.py

Every picture on corecredit.idlery.com is a crop of a real capture of the shipping app, or the
shipping app icon. A crop is the only edit made: nothing is redrawn, retouched or rearranged, and
no picture is ever enlarged past the size it was captured at.

The captures were taken minutes apart, so their totals differ. The crops below are chosen so that
no two of them disagree on the page: the dashboard shows the only running total.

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

# The share picture's crop: below the status bar, inside the scroll bar, down to a divider.
SHARE_DASHBOARD = ("Dashboard.png", (16, 178, 930, 1561))

# capture, crop box, output name, output widths. The last width is the size of the crop itself.
# Each crop runs from the left edge of a white area in the app to its right edge, so on the page
# the four line up on one sheet.
SHOTS = [
    # From the title down to the first divider in the list.
    ("Dashboard.png", (39, 214, 907, 1561), "home-dashboard", (600, 868)),
    # The card with the camera view in it, down to just under the view.
    ("lefttiltedphone.PNG", (41, 587, 905, 1328), "home-scan", (600, 864)),
    # One credited core, one returned core that is still owed and one that came back short.
    ("Cores.png", (0, 1136, 946, 1820), "home-rows", (600, 946)),
    # The Money card of the core that came back short.
    ("image5.png", (49, 900, 1121, 1706), "home-money", (600, 1072)),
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
    source, box = SHARE_DASHBOARD
    shot = Image.open(os.path.join(ROOT, source)).convert("RGB").crop(box)
    shot = shot.resize((484, round(shot.height * 484 / shot.width)), Image.LANCZOS)
    # A side margin in the app's own background color gives back what the crop loses to the scroll bar.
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
