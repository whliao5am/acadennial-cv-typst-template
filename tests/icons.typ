#import "../src/icons.typ": git-icon, google-scholar-icon
#set page(width: 240pt, height: 140pt, margin: 0pt)

// Fixed rectangles let the Python runner inspect each icon independently.
#place(top + left, dx: 10pt, dy: 10pt)[#link("https://example.com/git-default")[#git-icon(height: 40pt, baseline: 0%)]]
#place(top + left, dx: 70pt, dy: 10pt)[#link("https://example.com/git-red")[#git-icon(color: rgb("#d22345"), height: 40pt, baseline: 0%)]]
#place(top + left, dx: 130pt, dy: 10pt)[#google-scholar-icon(height: 40pt, baseline: 0%)]
#place(top + left, dx: 190pt, dy: 10pt)[#box(height: 40pt, baseline: 0%, image(bytes(read("google-scholar.svg").replace("currentColor", "#666666"))))]

#place(top + left, dx: 0pt, dy: 70pt)[#rect(width: 240pt, height: 60pt, fill: black, stroke: none)]
#place(top + left, dx: 10pt, dy: 80pt)[#link("https://example.com/git-white")[#git-icon(color: white, height: 40pt, baseline: 0%)]]
#place(top + left, dx: 70pt, dy: 80pt)[#git-icon(color: rgb("#d22345"), height: 40pt, baseline: 0%)]
#place(top + left, dx: 130pt, dy: 80pt)[#google-scholar-icon(color: white, height: 40pt, baseline: 0%)]
#place(top + left, dx: 190pt, dy: 80pt)[#box(height: 40pt, baseline: 0%, image(bytes(read("google-scholar.svg").replace("currentColor", "#ffffff"))))]
