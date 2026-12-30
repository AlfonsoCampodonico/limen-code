#!/usr/bin/env python3
"""Draws assets/icon.png, 1024 wide: two sides of a diff. Needs Pillow.
And the same as dev/linux/limen-code.svg, without the edge that macOS's have."""
from PIL import Image, ImageDraw

n = 4  # drawn larger, for smooth edges
im = Image.new("RGBA", (1024 * n, 1024 * n))
d = ImageDraw.Draw(im)
svg = []


def bar(x, y, w, h, colour, r=20):
    d.rounded_rectangle([x * n, y * n, (x + w) * n, (y + h) * n], r * n, fill=colour)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(r, h / 2):g}" fill="{colour}"/>')


bar(100, 100, 824, 824, "#1c2128", 185)
grey, red, green = "#57606a", "#ff6b64", "#4cc764"
for x, lines in ((190, [(250, grey), (180, grey), (270, red), (150, red), (0, grey), (220, grey)]),
                 (548, [(250, grey), (180, grey), (210, green), (285, green), (120, green), (220, grey)])):
    for i, (w, c) in enumerate(lines):
        if w:
            bar(x, 270 + i * 88, w, 44, c, 22)
im.resize((1024, 1024), Image.LANCZOS).save("assets/icon.png", optimize=True)
with open("dev/linux/limen-code.svg", "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="68 68 888 888">' + "".join(svg) + "</svg>\n")
