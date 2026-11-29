"""`sika mockup`: frame screenshots and compose store listings."""

import os

from sika.mockup.compose import ScreenComposer
from sika.mockup.config import TEMPLATE_RADII, MockupConfig
from sika.mockup.editor import ImageEditor
from sika.mockup.exporter import ImageExporter
from sika.mockup.layout import LayoutSpec
from sika.mockup.photoshop import DEFAULT_APP, PhotoshopBuilder
from sika.mockup.runner import BatchRunner
from sika.mockup.stores import check_canvas


def add_parser(commands):
    """Register ``mockup`` and its subcommands on the top-level ``sika`` parser."""
    parser = commands.add_parser(
        "mockup",
        help="Frame screenshots and compose app store listings",
        description="Frame screenshots and compose app store listings.",
    )
    subparsers = parser.add_subparsers(dest="mockup_command", required=True)

    frame = subparsers.add_parser(
        "frame", help="Round corners and add a border to screenshots"
    )
    frame.add_argument("input", help="Input file or directory")
    frame.add_argument(
        "-o", "--output-dir", default=os.path.join("output", "mockup"), help="Output directory"
    )
    frame.add_argument(
        "-f", "--format", choices=["png", "webp"], default="png", help="Export format"
    )
    frame.add_argument(
        "-t", "--border-type", choices=["color", "blur"], default="color", help="Border type"
    )
    frame.add_argument("-s", "--border-size", type=int, default=0, help="Border size in pixels")
    frame.add_argument(
        "-c", "--border-color", default="#FFFFFF", help="Border color (hex or name)"
    )
    frame.add_argument(
        "--template",
        choices=list(TEMPLATE_RADII),
        default="ios",
        help="Device template for default rounded corners",
    )
    frame.add_argument(
        "-r",
        "--radius",
        type=int,
        default=None,
        help="Corner rounding radius in pixels (overrides template default)",
    )
    frame.set_defaults(func=run_frame)

    compose = subparsers.add_parser(
        "compose",
        help="Compose store screenshots, layers, and a manifest from a layout spec",
    )
    compose.add_argument("spec", help="Layout spec JSON file")
    compose.add_argument(
        "-o", "--output-dir", default=os.path.join("output", "mockup"), help="Output directory"
    )
    compose.add_argument("--only", nargs="+", default=None, help="Screen ids to compose")
    compose.set_defaults(func=run_compose)

    photoshop = subparsers.add_parser(
        "photoshop",
        help="Build layered PSD masters and flattened PNGs from a compose manifest (macOS)",
    )
    photoshop.add_argument("manifest", help="manifest.json written by the compose command")
    photoshop.add_argument("--psd-dir", required=True, help="Directory for PSD masters")
    photoshop.add_argument("--png-dir", required=True, help="Directory for flattened PNG exports")
    photoshop.add_argument("--app", default=DEFAULT_APP, help="Photoshop application name")
    photoshop.add_argument("--only", nargs="+", default=None, help="Screen ids to build")
    photoshop.set_defaults(func=run_photoshop)
    return parser


def run_frame(args):
    config = MockupConfig(
        format=args.format,
        border_type=args.border_type,
        border_size=args.border_size,
        border_color=args.border_color,
        radius=args.radius,
        template=args.template,
    )
    runner = BatchRunner(config, ImageEditor(), ImageExporter())
    runner.process_path(args.input, args.output_dir)
    return 0


def run_compose(args):
    spec = LayoutSpec.load(args.spec)
    warning = check_canvas(spec.canvas.width, spec.canvas.height)
    if warning:
        print(f"Warning: {warning}")
    manifest = ScreenComposer(spec).compose_all(args.output_dir, args.only)
    print(f"Composed screens. Manifest: {manifest}")
    return 0


def run_photoshop(args):
    builder = PhotoshopBuilder(app=args.app)
    print(builder.build(args.manifest, args.psd_dir, args.png_dir, args.only))
    return 0
