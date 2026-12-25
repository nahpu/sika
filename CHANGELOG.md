# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `sika` CLI that combines nahpu-icon-generator (`sika icons`) and appstore-mockup (`sika mockup`), with both histories kept.
- `sika mockup frame` replaces the flag-only `appstore-mockup INPUT` call.

### Changed
- Every command writes under `output/` by default: `output/icons/` for the font, specimen, and catalog glyphs, and `output/mockup/` for screenshots.
- Icons are built at the size of Material icons: `--em-scale` defaults to `0.93` instead of `1.15`. Pass `--em-scale 1.15` to keep the earlier size.
- `sika icons lint` reads `anatomy.toml` from the parent of the input directory by default.
- The legacy flag-only `nahpu-icons --input ...` call is removed; use `sika icons build`.

## appstore-mockup [Unreleased]

### Added
- `compose` subcommand that builds store screenshots from a JSON layout spec: gradient backgrounds, frosted glass device frames with drop shadows, captions, and plain images.
- Compose writes flattened previews, per-layer PNGs, and a layer manifest.
- `retouch` option that paints out a stroke of one colour, such as the iPad screenshot-gesture mark.
- Per-element `source_dir` for device and image elements.
- `photoshop` subcommand that builds layered PSD masters, with smart-object screenshots and editable captions, and flattened PNG exports (macOS).
- `ipad` corner radius template.
- `duo` and `duo-outer` corner radius templates for the iPhone Duo inner and outer displays.
- `compose` warns when a canvas matches no App Store screenshot, product page header, or search results size.

### Changed
- Every command writes under `output/` by default: `output/icons/` for the font, specimen, and catalog glyphs, and `output/mockup/` for screenshots.
- Screenshots with an embedded colour profile are converted to sRGB when composed.

## appstore-mockup [0.1.0] - 2026-06-11

### Added
- Initial release of the `appstore-mockup` CLI tool to PyPI.
- Apply rounded corners based on device templates (`ios`, `android`, `macos`, `pc`) or custom radius.
- Add sleek glassmorphism (blurry) borders or solid color borders to screenshots.
- Batch process entire directories or individual images.
- Export results as PNG or lossless WEBP with transparent backgrounds.
