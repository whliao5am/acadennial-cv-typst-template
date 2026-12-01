#!/usr/bin/env python3
"""Compare all vendored scienceicons with the unmodified 0.1.0 package."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

import pymupdf as fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--typst", default="typst")
parser.add_argument("--reference", type=Path, required=True,
                    help="Directory of the original cached scienceicons 0.1.0 package")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[1]
out = args.output or Path(tempfile.mkdtemp(prefix="scienceicons-regression-"))
out.mkdir(parents=True, exist_ok=True)
metadata = tomllib.loads((args.reference / "typst.toml").read_text())["package"]
if metadata["name"] != "scienceicons" or metadata["version"] != "0.1.0":
    raise SystemExit("Reference must be the original scienceicons 0.1.0 package")
reference = (args.reference / "index.typ").read_text()
current = (repo / "src/vendor/scienceicons/index.typ").read_text()
# Keep a complete API comparison alongside the pixel check, including SVG exports.
reference_exports = re.findall(r"(?m)^#let ([\w-]+)", reference)
current_exports = re.findall(r"(?m)^#let ([\w-]+)", current)
if reference_exports != current_exports:
    raise SystemExit("Vendored scienceicons exports differ from the original package")
icons = [name for name in reference_exports if name.endswith("-icon")]
if len(icons) != 29:
    raise SystemExit(f"Expected 29 reference icons, found {len(icons)}")
(out / "reference.typ").write_text(reference)
(out / "current.typ").write_text(current)

for variant in ("reference", "current"):
    lines = [f'#import "{variant}.typ" as icons',
             '#set page(width: 420pt, height: 350pt, margin: 0pt)']
    for color in (None, '#d22345'):
        if color:
            lines.append('#pagebreak()')
        for i, name in enumerate(icons):
            x, y = 10 + 70 * (i % 6), 10 + 70 * (i // 6)
            color_arg = f'color: rgb("{color}"), ' if color else ''
            lines.append(f'#place(top + left, dx: {x}pt, dy: {y}pt)'
                         f'[#icons.{name}({color_arg}height: 40pt, baseline: 0%)]')
    fixture = out / f"{variant}-test.typ"
    fixture.write_text("\n".join(lines) + "\n")
    result = subprocess.run([args.typst, "compile", str(fixture), str(out / f"{variant}.pdf")],
                            capture_output=True, text=True)
    (out / f"{variant}.log").write_text(result.stderr)
    if result.returncode:
        raise SystemExit(result.stderr)
    if variant == "current" and "warning:" in result.stderr:
        raise SystemExit("Vendored code emitted compiler warnings:\n" + result.stderr)
    print(f"{variant}: {result.stderr.count('warning:')} compiler warnings")

with fitz.open(out / "reference.pdf") as before, fitz.open(out / "current.pdf") as after:
    if len(before) != 2 or len(after) != 2:
        raise SystemExit("Expected default and custom-color pages")
    for page_no, color in enumerate(("default", "custom red")):
        for i, name in enumerate(icons):
            x, y = 10 + 70 * (i % 6), 10 + 70 * (i // 6)
            rect = fitz.Rect(x, y, x + 40, y + 40)
            old = before[page_no].get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect)
            new = after[page_no].get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect)
            if (old.width, old.height, old.samples) != (new.width, new.height, new.samples):
                raise SystemExit(f"{name} ({color}) pixels changed")
        after[page_no].get_pixmap(matrix=fitz.Matrix(2, 2)).save(out / f"current-{page_no + 1}.png")
        print(f"{color}: all 29 icon crops pixel-identical")
print(f"PASS — all {len(reference_exports)} exports preserved; 58 icon comparisons match; artifacts in {out}")
