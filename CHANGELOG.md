# sika changelog

## Unreleased

- Use `sika icons build` for icon fonts and Flutter bindings, and `sika mockup frame` for screenshots. These replace the standalone commands.
- Icon builds now default to `output/icons/` and framed or composed screenshots to `output/mockup/`.

### Icons

- The default icon scale is now `0.93`. Use `--em-scale 1.15` to keep the previous size.
- `sika icons lint` looks for `anatomy.toml` in the input directory’s parent.

### Mockups

- `sika mockup frame` adds `ipad`, `duo`, and `duo-outer` templates.
- `sika mockup compose` builds store screenshots from JSON layouts and exports previews, PNG layers, and a manifest.
- Layouts support retouching and per-element source directories. Compose converts profiled images to sRGB and flags unrecognized App Store sizes.
- `sika mockup photoshop` exports layered PSDs with editable captions and flattened PNGs on macOS.

## Earlier release

The standalone screenshot tool was transferred from `appstore-mockup` 0.1.0 (now archieved) on 2026-06-11 with batch framing and transparent PNG and WebP exports.
