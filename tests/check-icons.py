#!/usr/bin/env python3
"""Check icon visibility/colors, link annotations, and the Google Scholar reference."""
import argparse
from collections import Counter
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import pymupdf as fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--typst", default="typst")
parser.add_argument("--package-cache-path")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[1]
out = args.output or Path(tempfile.mkdtemp(prefix="acadennial-icons-"))
out.mkdir(parents=True, exist_ok=True)
shutil.copyfile(repo / "src/icons.typ", out / "icons.typ")
shutil.copyfile(repo / "tests/google-scholar.svg", out / "google-scholar.svg")
source = (repo / "tests/icons.typ").read_text().replace('"../src/icons.typ"', '"icons.typ"')
(out / "test.typ").write_text(source)
command = [args.typst, "compile"]
if args.package_cache_path:
    command += ["--package-cache-path", args.package_cache_path]
result = subprocess.run(command + [str(out / "test.typ"), str(out / "icons.pdf")],
                        capture_output=True, text=True)
(out / "compile.log").write_text(result.stderr)
if result.returncode:
    raise SystemExit(result.stderr)

# scienceicons 0.1.0 contains 29 legacy raw SVG literals on Typst 0.15.1.
# Classify every warning separately; never exempt repository or other diagnostics.
known_warnings = 0
for warning in re.findall(r"(?m)^warning:.*?(?=^warning:|\Z)", result.stderr, re.S):
    lines = warning.splitlines()
    source_line = next((line for line in lines[1:] if "┌─" in line), "")
    if (lines[0] == "warning: no whitespace before raw text"
            and re.search(r"┌─ @preview/scienceicons:0\.1\.0/index\.typ:\d+:\d+$", source_line.strip())):
        known_warnings += 1
    else:
        raise SystemExit("Unexpected compiler warning:\n" + warning)
if known_warnings not in (0, 29):
    raise SystemExit(f"External warning count changed: {known_warnings}; expected 0 or 29")
print(f"Known external scienceicons:0.1.0 warnings: {known_warnings}; repository warnings: 0")

with fitz.open(out / "icons.pdf") as doc:
    if len(doc) != 1:
        raise SystemExit(f"Expected one icon test page, got {len(doc)}")
    page = doc[0]

    def pixels(x, y):
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(x, y, x + 40, y + 40),
                              colorspace=fitz.csRGB, alpha=False)
        samples = pix.samples
        return [tuple(samples[i:i + 3]) for i in range(0, len(samples), 3)]

    for name, x, y, expected in (
        ("default Git / white background", 10, 10, (102, 102, 102)),
        ("red Git / white background", 70, 10, (210, 35, 69)),
        ("white Git / black background", 10, 80, (255, 255, 255)),
        ("red Git / black background", 70, 80, (210, 35, 69)),
    ):
        count = sum(n for color, n in Counter(pixels(x, y)).items()
                    if all(abs(a - b) <= 2 for a, b in zip(color, expected)))
        if count < 1000:
            raise SystemExit(f"{name}: only {count} pixels match {expected}; icon missing or wrong color")
        print(f"{name}: {count} visible pixels in expected color")

    for name, y in (("gray Scholar / white background", 10), ("white Scholar / black background", 80)):
        current = pixels(130, y)
        reference = pixels(190, y)
        differences = sum(a != b for a, b in zip(current, reference))
        if differences:
            raise SystemExit(f"{name}: {differences} pixels differ from the original SVG reference")
        print(f"{name}: identical to original SVG reference")

    expected_links = {"https://example.com/git-default", "https://example.com/git-red",
                      "https://example.com/git-white"}
    links = {link.get("uri") for link in page.get_links()}
    if not expected_links <= links:
        raise SystemExit(f"Missing icon link annotations: {expected_links - links}")
    page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(out / "icons.png")
print(f"PASS — icon colors, visibility, unchanged Scholar pixels and links; artifacts in {out}")
