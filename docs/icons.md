# sika icons

Build the `NahpuIcons` TrueType font and its Flutter `IconData` class from SVG sources, then review the result on a PDF specimen sheet.

The NAHPU sources live in `examples/nahpu/icons/`: one outlined and one filled SVG per family in `svg/`, and the limb counts in `anatomy.toml`. Follow the [design contract](icons-design.md) when drawing.

## Commands

| Command | What it does |
| :--- | :--- |
| `sika icons build` | Compile the SVGs into a `.ttf` and write `nahpu_icons.dart` beside it. |
| `sika icons specimen FONT` | Render a PDF of every glyph, with size-ramp pages at 12–48 pt. |
| `sika icons lint` | Check the SVGs against the design contract and `anatomy.toml`. |
| `sika icons catalog` | Write the catalog-format SVG glyphs NAHPU ships as assets. |

`specimen` needs the optional extra: `uv tool install "sika[specimen]"`.

## Build the font

```bash
sika icons build -i examples/nahpu/icons/svg -o font-output/nahpu_font.ttf --specimen
```

| Option | Description | Default |
| :--- | :--- | :--- |
| `-i`, `--input` | Directory of SVG files. | `svg` |
| `-o`, `--output` | Output TTF path. | `font-output/nahpu_font.ttf` |
| `-f`, `--font-name` | Font family name. | `NahpuIcons` |
| `-w`, `--weight` | Override every stroke width. | each SVG's own |
| `--em-scale` | Optical size multiplier inside the em box. | `1.15` |
| `--keep-going` | Warn instead of failing when an icon has no geometry. | off |
| `--specimen` | Also render the specimen sheet. | off |

Codepoints are assigned from `U+E000` in alphabetical filename order, so adding or removing a family renumbers every icon after it. Always ship the `.ttf` and the Dart class together, and replace NAHPU's copy wholesale: `assets/fonts/nahpu_font.ttf` and `lib/services/types/nahpu_icons.dart`.

## Review the specimen

```bash
sika icons specimen font-output/nahpu_font.ttf
```

Check each icon on the size-ramp pages. An icon whose counters close up or whose strokes merge at 16 pt is not finished. Use `--no-size-ramp`, `--columns`, `--glyph-size`, and `--page-size a4` to change the sheet.

## Lint the sources

```bash
sika icons lint -i examples/nahpu/icons/svg
```

Lint checks the canvas, root attributes, unsupported SVG constructs, ink staying on the canvas, and that each outlined icon has a filled twin differing only in the root `fill`. It also compares the legs, antennae, and wings each family draws against `anatomy.toml`. The manifest is read from the input directory's parent; pass `-a PATH` to use another.

## Write the catalog-format glyphs

```bash
sika icons catalog -o ../nahpu/assets/icons/catalog_formats
```

These glyphs are drawn in code (`sika/icons/catalog.py`), not from the SVG sources. Each catalog format gets a `{format}_filled.svg` and `{format}_outlined.svg` on the Material 24dp grid. Without `-o` they go to `font-output/catalog_formats/`.

## Add an icon

1. Draw `{family}_outlined.svg` following the [design contract](icons-design.md), with a `data-role` on every element after the silhouette.
2. Copy it to `{family}_filled.svg` and change only the root `fill` to `currentColor`.
3. Add a `[{family}]` entry to `anatomy.toml`.
4. Run `sika icons lint`, then `sika icons build --specimen`.
5. Review the icon on the size-ramp pages, then copy the font and Dart class into NAHPU.

## Learn more

- [Icon design contract](icons-design.md)
- [sika mockup](mockup.md)
