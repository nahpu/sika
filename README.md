# sika

_System for Iconography and Kit Assembly_

Use `sika` to build icon fonts and Flutter bindings from SVG files or turn app screenshots into artwork for store listings.

## Install

```bash
uv tool install sika
```

To try `sika` without installing it, run `uvx sika --help`.

## Usage

### Build an icon font

From the repository root, build a font from the included NAHPU icons and generate a PDF preview.

```bash
sika icons build --input examples/nahpu/icons/svg --specimen
```

The command saves the TrueType font, Dart bindings, and PDF to `output/icons/`. For your own icons, replace `examples/nahpu/icons/svg` with your SVG directory and set `--font-name` to your font family name.

### Frame screenshots

Apply rounded iPad corners to a single screenshot, or add an 8-pixel blurred border to every screenshot in a directory.

```bash
sika mockup frame screenshot.png --template ipad
sika mockup frame screenshots --border-type blur --border-size 8 --format webp
```

Both commands save files to `output/mockup/`. The first exports a PNG, and the second exports WebP files.

Run `sika icons --help` or `sika mockup --help` to see all available subcommands.

## Development

```bash
uv sync --dev
uv run ruff check .
uv run pytest
```

## Learn more

- [sika icons](docs/icons.md)
- [sika mockup](docs/mockup.md)
- [Icon design contract](docs/icons-design.md)

`sika` supersedes [nahpu-icon-generator](https://github.com/nahpu/nahpu-icon-generator) and [appstore-mockup](https://github.com/hhandika/appstore-mockup).
