"""Holds the text that letters.lmn reads in PDFs against what poppler reads:
  limen build texts.lmn -o build/texts
  python3 dev/compare_text.py FILE.pdf...
It says how many of poppler's words are there, and fails under 97 of 100 where
poppler has words. It needs pdftotext."""
import collections, os, re, subprocess, sys, unicodedata

bad = 0
for path in sys.argv[1:]:
    path = os.path.realpath(path)
    r = subprocess.run([os.path.abspath("build/texts"), "--grant", "fs=" + os.path.dirname(path), "--", os.path.basename(path)], capture_output=True)
    p = subprocess.run(["pdftotext", "-raw", "-cropbox", path, "-"], capture_output=True)
    # poppler leaves some accents beside their letters, and signs of formulas
    # are put together in many ways: only plain words count
    words = lambda b: collections.Counter(w for w in re.findall(r"[^\W\d_]{3,}", unicodedata.normalize("NFKC", b.decode("utf-8", "replace"))) if w.isascii())
    own, other = words(r.stdout), words(p.stdout)
    n = sum(other.values())
    share = sum((own & other).values()) / n if n else 1
    failed = r.returncode != 0 or n > 20 and share < 0.97
    bad += failed
    said = (r.stderr.decode().strip().splitlines() or [""])[-1]
    lost = " ".join(w for w, _ in (other - own).most_common(8))
    print(f"{'BAD ' if failed else ''}{os.path.basename(path)}: {said}; {share:.1%} of {n} words" + (f"; not {lost}" if lost else ""))
sys.exit(bad > 0)
