# sika changelog

## Unreleased

- `sika icons build` and `sika mockup frame` replace the standalone icon and screenshot tools.
- By default, `sika` saves icon builds to `output/icons/` and framed or composed screenshots to `output/mockup/`.

### Icons

- The default icon scale is now `0.93`. Use `--em-scale 1.15` to keep the previous size.
- `sika icons lint` looks for `anatomy.toml` in the parent of the input directory.

### Mockups

- `sika mockup frame` now supports the `ipad`, `duo`, and `duo-outer` templates.
- `sika mockup compose` creates store screenshots from JSON layouts and exports previews, PNG layers, and a manifest.
- Layouts support retouching and separate source directories for individual elements.
- `sika mockup compose` converts images with embedded color profiles to sRGB and flags canvas sizes the App Store does not recognize.
- On macOS, `sika mockup photoshop` exports layered PSD files with editable captions and flattened PNG previews.

## Earlier release

The screenshot tool came from the now-archived `appstore-mockup` project. Version 0.1.0, released on 2026-06-11, supported batch framing and transparent PNG and WebP exports.
