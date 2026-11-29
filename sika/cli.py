"""Command line entry point for `sika`."""

import argparse
import sys
from importlib.metadata import PackageNotFoundError, version

from sika.icons import cli as icons_cli
from sika.mockup import cli as mockup_cli


def build_parser():
    parser = argparse.ArgumentParser(
        prog="sika",
        description="Design tools for the app and store artwork.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {_version()}")
    commands = parser.add_subparsers(dest="command", required=True)
    icons_cli.add_parser(commands)
    mockup_cli.add_parser(commands)
    return parser


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    args = build_parser().parse_args(argv)
    return args.func(args)


def _version():
    try:
        return version("sika")
    except PackageNotFoundError:
        return "unknown"
