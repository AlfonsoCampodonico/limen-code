"""Holds the single pages that pdf.lmn makes against the PDFs they are of, as
poppler draws both:
  limen build leaves.lmn -o build/leaves
  python3 dev/compare_pdf.py FILE.pdf...
It needs pdftoppm and Pillow."""
import glob, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops

LONG = 1000
bad = 0
for path in sys.argv[1:]:
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(path, d + "/in.pdf")
        r = subprocess.run([os.path.abspath("build/leaves"), "--grant", "fs=" + d, "--", "in.pdf", "leaf", str(LONG)], capture_output=True, text=True)
        said = (r.stdout.splitlines() or [r.stderr.strip()])[0]
        worst, unlike = 0, []
        for one in sorted(glob.glob(d + "/leaf-*.pdf"), key=lambda p: int(p[len(d) + 6:-4])):
            n = one[len(d) + 6:-4]
            subprocess.run(["pdftoppm", "-png", "-cropbox", "-scale-to", str(LONG), "-f", n, "-l", n, "-singlefile", d + "/in.pdf", d + "/a"], stderr=subprocess.DEVNULL)
            if not os.path.exists(d + "/a.png"):
                said += ", which poppler does not open"
                break
            subprocess.run(["pdftoppm", "-png", "-cropbox", "-scale-to", str(LONG), "-singlefile", one, d + "/b"], check=True, stderr=subprocess.DEVNULL)
            a, b = (Image.open(d + x).convert("L") for x in ("/a.png", "/b.png"))
            # a pixel more or less in a side is only rounding
            far = max(abs(x - y) for x, y in zip(a.size, b.size))
            if far > 1:
                unlike.append(n)
                continue
            if far:
                b = b.resize(a.size)
            # of the whole page, how much differs
            h = ImageChops.difference(a, b).histogram()
            share = sum(h[64:]) / sum(h)
            worst = max(worst, share)
            if share > 0.01:
                unlike.append(n)
        bad += bool(unlike) or r.returncode != 0
        print(f"{os.path.basename(path)}: {said}; differs in {worst:.2%} at most" + (f"; UNLIKE: {' '.join(unlike)}" if unlike else ""))
sys.exit(bad > 0)
