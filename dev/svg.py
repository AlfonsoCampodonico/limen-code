#!/usr/bin/env python3
"""Makes an SVG of what build/shot prints: dev/svg.py [dark] < IN > OUT."""
import re
import sys
from html import escape

LIGHT = {-1: "#1f2328", -2: "#8c959f", -3: "#0969da", -4: "#ff3b30", -5: "#ff9500", -6: "#ffcc00",
         -7: "#28cd41", -8: "#007aff", -9: "#af52de", -10: "#8e8e93", -11: "#ffffff", -12: "#ff2d55", -13: "#59adc4"}
DARK = {**LIGHT, -1: "#dfdfdf", -2: "#7d7d80", -3: "#0a84ff", -4: "#ff453a", -5: "#ff9f0a", -6: "#ffd60a",
        -7: "#32d74b", -8: "#0a84ff", -9: "#bf5af2", -10: "#98989d", -11: "#1e1e1e", -12: "#ff375f", -13: "#6ac4dc"}


def main():
    inks = DARK if "dark" in sys.argv else LIGHT
    whole = sys.stdin.read()
    width, height = re.search(r"width: ([\d.]+), height: ([\d.]+)", whole).groups()
    text = whole[whole.index('drawn: "') + 8:whole.rindex('"')]
    # as Limen prints a Str: \\ddd is a byte
    data = re.sub(rb"\\(\d{3}|.)", lambda m: bytes([int(m[1])]) if len(m[1]) == 3 else
                  {b"n": b"\n", b"t": b"\t", b"r": b"\r"}.get(m[1], m[1]), text.encode())
    print(f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}'>")
    print(drawn(data, inks))
    print("</svg>")


def colour(n, much, inks):
    n = int(n)
    return f"fill='{inks[n] if n < 0 else f'#{n:06x}'}' fill-opacity='{much}'"


def drawn(b, inks):
    out, i = [], 0

    def word():
        nonlocal i
        j = b.index(b" ", i)
        w, i = b[i:j].decode(), j + 1
        return w

    def raw(n):
        nonlocal i
        w, i = b[i:i + n], i + n + 1
        return w

    while i < len(b):
        k = word()
        if k == "b":
            x, y, w, h, c, m = (word() for _ in range(6))
            out.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' {colour(c, m, inks)}/>")
        elif k == "w":
            x, y, size, on, face, c, m, n = (word() for _ in range(8))
            t = escape(raw(int(n)).decode())
            face, size = int(face), float(size)
            out.append(f"<text x='{x}' y='{float(y) + size * .36}' font-size='{size}' xml:space='preserve' "
                       f"font-family='{'JB' if face >= 4 else 'sans-serif'}' font-weight='{700 if face & 1 else 400}' "
                       f"text-anchor='{['start', 'middle', 'end'][int(on)]}' {colour(c, m, inks)}>{t}</text>")
        elif k == "p":
            x, y, w, h, n = (word() for _ in range(5))
            out.append(f"<svg x='{x}' y='{y}' width='{w}' height='{h}'>{drawn(raw(int(n)), inks)}</svg>")
        elif k == "(":
            x, y, w, h = (word() for _ in range(4))
            out.append(f"<svg x='{x}' y='{y}' width='{w}' height='{h}' viewBox='{x} {y} {w} {h}'>")
        elif k == ")":
            out.append("</svg>")
        elif k in ("f", "s"):
            wide = word() if k == "s" else ""
            c, m, n = (word() for _ in range(3))
            at = [f"{word()},{word()}" for _ in range(int(n))]
            if k == "f":
                out.append(f"<polygon points='{' '.join(at)}' {colour(c, m, inks)}/>")
            else:
                ink = colour(c, m, inks).replace("fill", "stroke")
                out.append(f"<polyline points='{' '.join(at)}' fill='none' stroke-width='{wide}' {ink}/>")
        elif k == "d":
            x, y, r, c, m = (word() for _ in range(5))
            out.append(f"<circle cx='{x}' cy='{y}' r='{r}' {colour(c, m, inks)}/>")
        elif k == "o":
            x, y, r, w, c, m = (word() for _ in range(6))
            ink = colour(c, m, inks).replace("fill", "stroke")
            out.append(f"<circle cx='{x}' cy='{y}' r='{r}' fill='none' stroke-width='{w}' {ink}/>")
        else:
            raise SystemExit(f"what is {k!r}?")
    return "\n".join(out)


main()
