# sika mockup

Turn raw app screenshots into store artwork: framed screenshots, composed store listings, and layered Photoshop masters.

The NAHPU layout specs live in `examples/nahpu/_layouts/`.

## Commands

| Command | What it does |
| :--- | :--- |
| `sika mockup frame INPUT` | Round the corners of a screenshot or a folder of them and add a border. |
| `sika mockup compose SPEC` | Build store screenshots, layers, and a manifest from a layout spec. |
| `sika mockup photoshop MANIFEST` | Build layered PSD masters and flattened PNGs from a manifest (macOS). |

## Frame screenshots

```bash
sika mockup frame ./images -t blur -s 40 -f webp
```

| Option | Description | Default |
| :--- | :--- | :--- |
| `INPUT` | An image or a directory of images. | |
| `-o`, `--output-dir` | Output directory. | `output/mockup` |
| `-f`, `--format` | `png` or `webp`. | `png` |
| `-t`, `--border-type` | `color` or `blur` (frosted glass). | `color` |
| `-s`, `--border-size` | Border width in pixels. | `0` |
| `-c`, `--border-color` | Hex or named color for `color` borders. | `#FFFFFF` |
| `--template` | Device corner radius: `ios`, `duo`, `duo-outer`, `ipad`, `android`, `macos`, `pc`. | `ios` |
| `-r`, `--radius` | Corner radius in pixels; overrides the template. | template |

## Compose store screenshots

```bash
sika mockup compose examples/nahpu/_layouts/iphone.json -o output/mockup/iphone
```

Compose writes a flattened preview per screen to `previews/`, each layer as a canvas-sized PNG to `layers/`, and a `manifest.json` describing the stack. Use `--only` with screen ids to compose a subset. It warns when the canvas matches no size App Store Connect accepts.

A layout spec describes each screenshot as stacked elements over a gradient background:

```json
{
  "canvas": { "width": 1320, "height": 2868 },
  "background": {
    "direction": "to-bottom-right",
    "stops": [
      { "color": "#BCE6D5", "position": 0 },
      { "color": "#F8FAE1", "position": 1 }
    ]
  },
  "fonts": {
    "headline": { "postscript_name": "Merriweather-Bold", "file": "fonts/Merriweather-Bold.ttf" }
  },
  "source_dir": "screens",
  "screens": [
    {
      "id": "01-specimens",
      "elements": [
        { "type": "text", "text": "Every specimen,\nevery part", "font": "headline", "size": 100, "top": 0.058 },
        { "type": "device", "image": "phone.png", "radius": 92, "crop": [0, 180, 0, 0], "cy": 0.56, "max_width": 0.9, "max_height": 0.76 }
      ]
    }
  ]
}
```

- Positions (`cx`, `cy`, `top`) and boxes (`max_width`, `max_height`) are fractions of the canvas. Font `size` is in pixels.
- `text` is centred on `cx`, with `top` at the top of the inked text. Lines break at `\n` and at `max_width`. `tracking` is in thousandths of an em.
- `device` fits a screenshot in its box inside a frosted glass frame. `crop` trims left, top, right, and bottom source pixels. `radius` is in source pixels; otherwise the `template` default applies. `retouch` paints out a one-colour stroke, such as the iPad gesture mark: `{ "box": [1600, 2352, 1668, 2420], "color": "#FFFFFF" }`.
- `image` places a plain image, such as a logo, with optional `opacity`.
- `device` and `image` can set their own `source_dir`.
- `frame` tunes the glass mat in CSS pixels of a 500px reference panel: `border`, `color`, `backdrop_blur`, `hairline`, and `shadow_*`.
- Relative paths resolve against the spec's folder. Screenshots with an embedded colour profile, such as Display P3, are converted to sRGB.

## Build Photoshop masters (macOS)

```bash
sika mockup photoshop output/mockup/iphone/manifest.json --psd-dir output/mockup/masters --png-dir output/mockup/screenshots
```

Each device becomes a group with `Shadow`, `Glass mat`, `Screen shape`, and a `Screenshot` smart object, so a new capture can be swapped in. Captions are editable text layers; install the font for Photoshop first. The command drives `Adobe Photoshop 2026` through AppleScript; pass `--app` for another version.

## Learn more

- [sika icons](icons.md)
