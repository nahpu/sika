# sika

_System for Iconography and Kit Assembly_

Design tools for the NAHPU app and store artwork. sika builds the app's icon font from SVG sources and turns screenshots into store listings.

## Install

```bash
uv tool install sika
```

Or run it without installing: `uvx sika --help`.

## Usage

| Command       | What it does                                                                                    |
| :------------ | :---------------------------------------------------------------------------------------------- |
| `sika icons`  | Build the icon font and Flutter bindings, render specimens, lint sources, write catalog glyphs. |
| `sika mockup` | Frame screenshots, compose store listings, and build Photoshop masters.                         |

Run `sika <command> --help` for options.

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

sika supersedes [nahpu-icon-generator](https://github.com/nahpu/nahpu-icon-generator) and [appstore-mockup](https://github.com/hhandika/appstore-mockup).
