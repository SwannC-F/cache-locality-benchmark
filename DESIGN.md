# Design rules for the web page

The page reads like a component datasheet: a measured result, stated once, with the figures that back it.

## Colour

| Token | Value | Use |
|---|---|---|
| paper | `#fbfcfe` | background |
| ink | `#1b2a4a` | text, rules, selected buttons |
| ink-2 | `#42506d` | secondary text |
| rule | `#d8deea` | table and spec lines |
| signal | `#1d3fbf` | the fastest order, the read cell, links: the only saturated colour |
| band 1 to 4 | `#eef3ff` → `#c9d6f7` | where the matrices fit: L1, L2, L3, main memory, lighter to darker |

The three groups of loop orders keep one colour each, from strong to faint: signal blue for the row-walking orders (`ikj`, `kij`), slate `#6e7a94` for the mixed ones (`ijk`, `jik`), pale `#a5b0c6` for the column-walking ones (`jki`, `kji`). Within a group the second order is dashed.

## Type

Archivo only, condensed (`font-stretch: 87%`) and extra bold for headings, regular width for text. Loop orders and code in the system monospace. Numbers in tables use tabular figures.

## Layout

- Sections are sheets separated by a 2 px ink rule, 1240 px wide at most.
- The top sheet: the claim, the lead and the spec list on the left (380 px), Figure 1 on the right.
- Figure 2 sits beside its explanation; the table of one size follows; the notes close the page.
- Below 960 px everything stacks in one column.

## Figures

- Every figure has a numbered caption that says what is drawn.
- The cache levels are bands behind the data, labelled above the plot area so labels never cross a line.
- Line labels sit at the right end and are pushed apart, never overlapping the axis.
- Pointing at Figure 1 shows a crosshair and every order's value at that size; clicking a line singles it out.

## Motion

One animation: Figure 2 steps through eight reads, once when it comes into view and again on each button. With reduced motion it shows the final state at once.

## Words

Plain statements of what was measured. Every number on the page comes from `site/data.json`, built from `data/benchmark_results.csv` by `scripts/build_site_data.py`. Nothing about the cache is claimed as measured: it is inferred from timings and working-set sizes, and the page says so.
