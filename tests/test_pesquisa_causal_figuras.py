"""Figures of the causal-evidence article: no figure without a claim, and PNG on disk = code.

Each of the six figures is redrawn from ``data/raw`` by
``scripts/make_figures_pesquisa_causal.py`` in five languages. Here every text is measured in the
shipped fonts against its declared budget (width, margin, cut, collision, contrast) and the
committed PNG must match the fresh render. The committed PNGs were drawn with Pillow built with
libraqm; a wheel without it lays text out slightly differently (and cannot draw Hebrew at all), so
the comparison tolerates a small mean difference and Hebrew is skipped there. The data asserts
(counts, sums, equality with the per-episode table) run inside ``carregar()``.
"""

import importlib.util
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops, ImageStat, features

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "make_figures_pc", RAIZ / "scripts" / "make_figures_pesquisa_causal.py"
)
F = importlib.util.module_from_spec(spec)
sys.modules["make_figures_pc"] = F
spec.loader.exec_module(F)


@pytest.mark.parametrize("lang", ["pt-br", "en", "es", "it", "he"])
def test_figures_fit_their_budgets_and_the_committed_png_matches_the_code(lang):
    if lang == "he" and not features.check("raqm"):
        pytest.skip("Hebrew needs Pillow built with libraqm")
    F.configurar(lang)
    telas = F.construir()
    assert F.violacoes(telas) == []
    assert len(telas) == 6
    for t in telas:
        png = F.SAIDA / f"fig-{t.fig}.png"
        assert png.exists(), png
        lido, novo = Image.open(png).convert("RGB"), t.final()
        assert lido.size == novo.size, png
        media = ImageStat.Stat(ImageChops.difference(lido, novo)).mean
        assert sum(media) / 3 < 8, (png, media)
