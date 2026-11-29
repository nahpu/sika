import re

import pytest
from shapely.geometry import Polygon

from sika.cli import main as sika_main
from sika.icons.catalog import GLYPHS, CatalogGlyphError, to_svg, write_catalog_glyphs

NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def _path_numbers(svg_text):
    d = re.search(r' d="([^"]+)"', svg_text).group(1)
    return [float(n) for n in NUMBER.findall(d)]


def test_every_format_gets_a_filled_and_outlined_pair(tmp_path):
    written = write_catalog_glyphs(tmp_path)

    names = sorted(p.name for p in written)
    expected = sorted(
        f"{fmt}_{variant}.svg" for fmt in GLYPHS for variant in ("filled", "outlined")
    )
    assert names == expected
    # Drawn ahead of NAHPU's paleontology support.
    assert "paleontology_filled.svg" in names


def test_glyphs_sit_inside_the_material_live_area(tmp_path):
    for path in write_catalog_glyphs(tmp_path):
        text = path.read_text()
        assert 'viewBox="0 0 24 24"' in text
        numbers = _path_numbers(text)
        assert min(numbers) >= 2.0, path.name
        assert max(numbers) <= 22.0, path.name


def test_variants_differ(tmp_path):
    write_catalog_glyphs(tmp_path)
    for fmt in GLYPHS:
        filled = (tmp_path / f"{fmt}_filled.svg").read_text()
        outlined = (tmp_path / f"{fmt}_outlined.svg").read_text()
        assert filled != outlined, fmt


def test_output_is_deterministic(tmp_path):
    first = {p.name: p.read_text() for p in write_catalog_glyphs(tmp_path / "a")}
    second = {p.name: p.read_text() for p in write_catalog_glyphs(tmp_path / "b")}
    assert first == second


def test_ink_outside_the_live_area_fails():
    with pytest.raises(CatalogGlyphError):
        to_svg(Polygon([(0, 0), (24, 0), (24, 24), (0, 24)]), "oversized")


def test_cli_writes_the_glyphs(tmp_path, capsys):
    assert sika_main(["icons", "catalog", "--output", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.svg"))) == 2 * len(GLYPHS)
    assert "Wrote" in capsys.readouterr().out
