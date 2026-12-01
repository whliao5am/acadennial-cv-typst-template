# Icon regressions

Install Typst and `python -m pip install -r tests/requirements.txt`, then run:

```sh
python tests/check-icons.py --typst typst --output /tmp/acadennial-icons
```

This tests the local `src/`, including the vendored scienceicons compatibility
copy. The fixture checks the default gray and custom red Git icon on white,
white/red icons on black, and clickable links. Google Scholar crops must match
the original SVG reference from main commit
`6697b856e91ee3bc44645da3dacdd18c12527dfa` pixel for pixel. Any compiler warning
or error fails. PDF, PNG, and full compiler log remain in the output folder.

To verify the vendored scienceicons against the original cached 0.1.0 package:

```sh
python tests/check-scienceicons.py --typst typst \
  --reference /path/to/typst/packages/preview/scienceicons/0.1.0 \
  --output /tmp/scienceicons-comparison
```

This checks all exported names and all 29 icons in default and custom colors
(58 pixel comparisons). Only the original reference is allowed to emit its
legacy warnings; the current vendored code must compile without warnings.
The original package is not duplicated in this repository.
