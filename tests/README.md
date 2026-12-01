# Icon regressions

Install Typst and `python -m pip install -r tests/requirements.txt`, then run:

```sh
python tests/check-icons.py --typst typst --output /tmp/acadennial-icons
```

This tests the local `src/icons.typ`. The fixture checks the default gray and
custom red Git icon on white, white/red icons on black, and clickable links.
Google Scholar crops must match the original SVG reference from main commit
`6697b856e91ee3bc44645da3dacdd18c12527dfa` pixel for pixel.

Every compiler warning fails except the 29 known raw-text warnings from
`@preview/scienceicons:0.1.0/index.typ` on Typst 0.15.1. The runner reports that
count explicitly; Typst 0.14.2 produces none. Repository warnings and any other
external warning fail. PDF, PNG, and full compiler log remain in the output folder.
