# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the README banner, finding cards and a bar chart from a spec, in five languages.

Purpose
-------
Draws every picture of the README from ``output/results.json``, ``output/pesquisa-causal.json``,
``output/literatura.json`` and ``data/curated/mandatos.csv``; no number is typed by hand. Claim map
("no picture without a claim"): the banner and card 1, how many of the printed numbers do not
reproduce under the verdict rule; card 2 and the chart, the verdict count of every printed number;
card 3, the share of months of the terms of office since 1964 that the infographic leaves out
(a description of coverage, not a statement about intent); card 4, how many of the policy
episodes have no quartile-1 study in the literature layer. Descriptive only: the primary
specifications were fixed after an exploratory pass over the data, and no government is ranked.

Inputs
------
``SPEC``: per-language texts, a ``facts()`` callable, four cards, one chart.

Outputs
-------
``banner-<lang>-<theme>.svg``, ``cards-<lang>-<theme>.svg``, ``chart-<lang>-<theme>.svg`` for the
languages en, pt-BR, es, it, he and the themes light, dark.

How to run
----------
``python3 assets/brand/make_brand.py`` from the repository root (standard library, plus Pillow for the dark laboratory mark).

Status
------
Presentation of results already registered; nothing here is an analysis.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765. https://github.com/ulissesflores/brazil-governments-factcheck
"""

# ruff: noqa: E501

from __future__ import annotations

from html import escape
from pathlib import Path

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
LANGS = ("en", "pt-BR", "es", "it", "he")
MARKS = {
    "en": dict(rtl=False, thousands=",", decimal="."),
    "pt-BR": dict(rtl=False, thousands=".", decimal=","),
    "es": dict(rtl=False, thousands=".", decimal=","),
    "it": dict(rtl=False, thousands=".", decimal=","),
    "he": dict(rtl=True, thousands=",", decimal="."),
}
THEMES = {
    "dark": dict(
        bg="#0f1115",
        panel="#171a21",
        line="#343b47",
        ink="#e6e8ec",
        mute="#a3acb9",
        acc="#fb923c",
        on_acc="#2a1203",
        neg="#60a5fa",
        flat="#7b8696",
    ),
    "light": dict(
        bg="#ffffff",
        panel="#f3f5f8",
        line="#c6ccd6",
        ink="#1b1f27",
        mute="#4d5766",
        acc="#c2410c",
        on_acc="#ffffff",
        neg="#1d4ed8",
        flat="#8b95a5",
    ),
}


def fmt(value: float, lang: str, decimals: int = 0, sign: bool = False) -> str:
    """Format a number with the separators of the language (true minus sign, LRM in Hebrew)."""
    t = MARKS[lang]
    s = (
        f"{abs(value):,.{decimals}f}".replace(",", "\0")
        .replace(".", t["decimal"])
        .replace("\0", t["thousands"])
    )
    mark = "\u200e" if t["rtl"] else ""
    if value < 0:
        return mark + "\u2212" + s
    return mark + (("+" + s) if sign and value > 0 else s)


def wrap(s: str, width: int) -> list[str]:
    """Split text into lines of at most ``width`` characters, breaking only between words."""
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def text(x, y, s, fill, size, weight=400, anchor="start", rtl=False, mono=False) -> str:
    """Return an SVG text element; ``anchor`` is visual (``start`` = left edge, also in RTL)."""
    d = ' direction="rtl" unicode-bidi="plaintext"' if rtl else ""
    if rtl and anchor in ("start", "end"):
        anchor = "end" if anchor == "start" else "start"
    fam = MONO if mono else FONT
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}"{d} font-family="{fam}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{escape(s)}</text>'
    )


def svg(w: int, h: int, alt: str, body: list[str]) -> str:
    """Wrap drawing elements in an accessible SVG document."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(alt)}"><title>{escape(alt)}</title>{"".join(body)}</svg>\n'
    )


def mark_bars(x: int, y: int, c: dict) -> str:
    """Default mark: a panel with three horizontal bars, the first one in the accent colour."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    for i in range(3):
        ry = y + 26 + i * 38
        fill = c["acc"] if i == 0 else c["flat"]
        g.append(f'<rect x="{x + 26}" y="{ry}" width="98" height="28" rx="7" fill="{fill}"/>')
        g.append(
            f'<rect x="{x + 40}" y="{ry + 11}" width="{54 if i == 0 else 38}" height="6" rx="3" '
            f'fill="{c["on_acc"] if i == 0 else c["bg"]}" opacity="0.85"/>'
        )
    return "".join(g)


def mark_wave(x: int, y: int, c: dict) -> str:
    """Mark for noise and signal: a flat line with one accent spike inside a panel."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    pts = [
        (24, 80),
        (44, 74),
        (58, 86),
        (72, 70),
        (82, 92),
        (94, 60),
        (104, 98),
        (114, 76),
        (126, 82),
    ]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x + px} {y + py}" for i, (px, py) in enumerate(pts))
    g.append(
        f'<path d="{path}" fill="none" stroke="{c["flat"]}" stroke-width="5" stroke-linecap="round" '
        f'stroke-linejoin="round"/>'
    )
    g.append(f'<circle cx="{x + 94}" cy="{y + 60}" r="9" fill="{c["acc"]}"/>')
    g.append(
        f'<line x1="{x + 24}" y1="{y + 118}" x2="{x + 126}" y2="{y + 118}" stroke="{c["line"]}" stroke-width="3"/>'
    )
    return "".join(g)


def mark_gap(x: int, y: int, c: dict) -> str:
    """Mark for an estimate against a measurement: a tall outlined bar beside a short accent bar."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    g.append(
        f'<rect x="{x + 28}" y="{y + 26}" width="38" height="98" rx="8" fill="none" '
        f'stroke="{c["flat"]}" stroke-width="5" stroke-dasharray="9 7"/>'
    )
    g.append(f'<rect x="{x + 84}" y="{y + 100}" width="38" height="24" rx="8" fill="{c["acc"]}"/>')
    g.append(
        f'<line x1="{x + 24}" y1="{y + 126}" x2="{x + 126}" y2="{y + 126}" stroke="{c["line"]}" stroke-width="3"/>'
    )
    return "".join(g)


MARK_FUNCS = {"bars": mark_bars, "wave": mark_wave, "gap": mark_gap}


def banner(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return the README banner for one language and theme (``{name}`` fields of the tag are filled from ``spec["vars"]``)."""
    c, T = THEMES[theme], spec["text"][lang]
    tag = T["tag"].format(**spec["vars"](facts, lang)) if "vars" in spec else T["tag"]
    rtl = MARKS[lang]["rtl"]
    w, h = 1280, 300
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    mark = MARK_FUNCS[spec.get("mark", "bars")]
    if rtl:
        body.append(mark(w - 70 - 150, 75, c))
        ax = w - 70 - 150 - 36
    else:
        body.append(mark(70, 75, c))
        ax = 70 + 150 + 36
    side = "end" if rtl else "start"
    body.append(text(ax, 110, spec["repo"], c["acc"], 20, 600, side, mono=True))
    body.append(
        text(
            ax,
            168,
            T["title"],
            c["ink"],
            min(56, int(930 / (len(T["title"]) * 0.52))),
            700,
            side,
            rtl,
        )
    )
    for k, line in enumerate(wrap(tag, 78 if not rtl else 66)):
        body.append(text(ax, 212 + k * 30, line, c["ink"], 22, 400, side, rtl))
    body.append(text(ax, 276, T["chips"], c["mute"], 16, 400, side, rtl))
    return svg(w, h, f"{spec['repo']}: {tag}", body)


def cards(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return the four finding cards; ``spec["cards"]`` gives value callables and tones."""
    c, T = THEMES[theme], spec["text"][lang]
    rtl = MARKS[lang]["rtl"]
    shown = [card["value"](facts, lang) for card in spec["cards"]]
    w, h, cw, gap = 1280, 220, 292, 20
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    order = list(range(4))
    if rtl:
        order.reverse()
    for pos, i in enumerate(order):
        x = 30 + pos * (cw + gap)
        body.append(
            f'<rect x="{x}" y="24" width="{cw}" height="172" rx="14" fill="{c["panel"]}" '
            f'stroke="{c["line"]}" stroke-width="1.5"/>'
        )
        cx = x + cw - 24 if rtl else x + 24
        anchor = "end" if rtl else "start"
        fill = c.get(spec["cards"][i].get("tone", "ink"), c["ink"])
        size = 50 if len(shown[i]) <= 8 else 38
        body.append(text(cx, 90, shown[i], fill, size, 700, anchor))
        label = (
            T["cards"][i].format(**spec["vars"](facts, lang)) if "vars" in spec else T["cards"][i]
        )
        for k, line in enumerate(wrap(label, 30 if not rtl else 26)[:4]):
            body.append(text(cx, 124 + k * 21, line, c["ink"], 15, 400, anchor, rtl))
    v = spec["vars"](facts, lang) if "vars" in spec else {}
    alt = "; ".join(f"{n} {lbl.format(**v)}" for n, lbl in zip(shown, T["cards"], strict=True))
    return svg(w, h, alt, body)


def chart(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return a horizontal bar chart: one bar per row of ``spec["chart"]["rows"]``, common scale."""
    c, T = THEMES[theme], spec["text"][lang]
    ch = spec["chart"]
    rtl = MARKS[lang]["rtl"]
    rows = [(r["label"][lang], r["value"](facts), r.get("tone", "flat")) for r in ch["rows"]]
    dec = ch.get("decimals", 0)
    w = 1280
    top, rh = 96, 52
    h = top + rh * len(rows) + 70
    vmax = max(abs(v) for _, v, _ in rows)
    lab_w, val_w = 420, 150
    x0 = w - 40 - lab_w if rtl else 40 + lab_w
    span = w - 80 - lab_w - val_w
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    body.append(
        text(
            w - 40 if rtl else 40,
            52,
            T["chart_title"],
            c["ink"],
            min(26, int(1160 / (len(T["chart_title"]) * 0.56))),
            700,
            "end" if rtl else "start",
            rtl,
        )
    )
    for i, (label, v, tone) in enumerate(rows):
        y = top + i * rh
        n = max(2, round(span * abs(v) / vmax)) if vmax else 2
        bare = v == 0 and not ch.get("zero_stub", True)  # a zero draws no bar when the spec says so
        n = 0 if bare else n
        fill = c.get(tone, c["flat"])
        if rtl:
            bx = x0 - n
            if not bare:
                body.append(
                    f'<rect x="{bx}" y="{y}" width="{n}" height="30" rx="6" fill="{fill}"/>'
                )
            body.append(text(w - 40, y + 21, label, c["ink"], 18, 500, "end", True))
            body.append(text(bx - 14, y + 22, fmt(v, lang, dec), c["ink"], 19, 700, "end"))
        else:
            if not bare:
                body.append(
                    f'<rect x="{x0}" y="{y}" width="{n}" height="30" rx="6" fill="{fill}"/>'
                )
            body.append(text(40, y + 21, label, c["ink"], 18, 500, "start"))
            body.append(text(x0 + n + 14, y + 22, fmt(v, lang, dec), c["ink"], 19, 700, "start"))
    foot = ch.get("note", {}).get(lang, "")
    if foot:
        body.append(
            text(
                w - 40 if rtl else 40,
                h - 24,
                foot,
                c["mute"],
                15,
                400,
                "end" if rtl else "start",
                rtl,
            )
        )
    alt = f"{T['chart_title']}: " + "; ".join(f"{a} {fmt(v, lang, dec)}" for a, v, _ in rows)
    return svg(w, h, alt, body)


def write_all(spec: dict, out: Path, facts: dict) -> list[str]:
    """Write every SVG and return the file names."""
    names = []
    for lang in LANGS:
        for theme in THEMES:
            drawn = {
                "banner": banner(spec, lang, theme, facts),
                "cards": cards(spec, lang, theme, facts),
                "chart": chart(spec, lang, theme, facts),
            }
            for kind, source in drawn.items():
                name = f"{kind}-{lang}-{theme}.svg"
                (out / name).write_text(source, encoding="utf-8")
                names.append(name)
    return names


# --------------------------------------------------------------------------------------------
# Repository-specific part: where each number comes from, and the five-language texts.
# --------------------------------------------------------------------------------------------

import copy  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
from datetime import date  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
MONTH = 30.4375  # days per month, as in ``code/govfc/mandatos.py`` and the methodology
SPENDING = "28"  # the spending episode of the causal layer, not one of the policy episodes


def measure() -> dict:
    """Read every number the pictures show from the sealed outputs and the terms table.

    Returns
    -------
    dict
        The verdict counts, the months of the terms of office that the infographic leaves out
        (the Military Junta sits inside the 1967-1974 column, as in ``govfc.mandatos``), the
        reference date of the last term and the policy episodes with no quartile-1 study; also
        written to ``facts.json`` and locked by ``tests_readme/test_brand_numbers.py``.
    """
    res = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
    verdicts = res["resumo"]["total"]
    with (ROOT / "data" / "curated" / "mandatos.csv").open(encoding="utf-8", newline="") as fh:
        terms = list(csv.DictReader(fh))
    omitted = covered = 0.0
    for t in terms:
        months = (date.fromisoformat(t["saida"]) - date.fromisoformat(t["posse"])).days / MONTH
        if t["no_infografico"] == "NAO" and t["id"] != "junta":
            omitted += months
        else:
            covered += months
    lit = json.loads((ROOT / "output" / "literatura.json").read_text(encoding="utf-8"))
    causal = json.loads((ROOT / "output" / "pesquisa-causal.json").read_text(encoding="utf-8"))
    per_episode = causal["camadas"]["q1"]["por_episodio"]
    episodes = [e["numero"] for e in lit["episodios"]]
    return {
        "printed": sum(verdicts.values()),
        "reproduce": verdicts["REPRODUZ"],
        "approximate": verdicts["APROXIMADO"],
        "not_reproduce": verdicts["NAO_REPRODUZ"],
        "not_verified": verdicts["NAO_VERIFICADO"],
        "months_omitted": omitted,
        "months_total": omitted + covered,
        "share_omitted": 100 * omitted / (omitted + covered),
        "reference_date": terms[-1]["saida"],
        "episodes": len(episodes),
        "episodes_without_q1": sum(1 for e in episodes if per_episode[e][0] == 0),
    }


def _vars(f: dict, lang: str) -> dict:
    return {
        "total": fmt(f["printed"], lang),
        "nao": fmt(f["not_reproduce"], lang),
        "approx": fmt(f["approximate"], lang),
        "pct": fmt(f["share_omitted"], lang, 1),
        "om": fmt(f["months_omitted"], lang, 1),
        "tot": fmt(f["months_total"], lang, 1),
        "date": f["reference_date"],
    }


def _row(en, pt, es, it, he):
    return {"en": en, "pt-BR": pt, "es": es, "it": it, "he": he}


SPEC = {
    "repo": "brazil-governments-factcheck",
    "mark": "bars",
    "vars": _vars,
    "text": {
        "en": dict(
            title="Brazil X-Ray by Government",
            tag="{total} numbers on a viral infographic checked against public data: {nao} do not reproduce with the primary series; {pct}% of the months since 1964 are missing.",
            chips="one rule fixed in code  ·  hash-chained public data  ·  no score of merit",
            cards=[
                "of the printed numbers do not reproduce with the primary public series set in code",
                "of the printed numbers match at the printed precision; another {approx} approximate",
                "of the months between 1964 and {date} left out by the infographic ({om} of {tot})",
                "policy episodes with no quartile-1 study in the literature layer",
            ],
            chart_title="The printed numbers of the infographic by verdict, under one rule fixed in code",
            note="Descriptive: specifications were fixed after an exploratory pass. Public data up to {date}; no government is given a merit score.",
        ),
        "pt-BR": dict(
            title="Raio-X do Brasil por Governo",
            tag="{total} números de um infográfico viral conferidos contra dados públicos: {nao} não se reproduzem com a série primária e {pct}% dos meses desde 1964 ficam de fora.",
            chips="uma regra fixada em código  ·  dados públicos com cadeia de hash  ·  sem nota de mérito",
            cards=[
                "dos números impressos não se reproduzem com a série pública primária fixada em código",
                "dos números impressos batem na precisão impressa; outros {approx} se aproximam",
                "dos meses entre 1964 e {date} que o infográfico deixa de fora ({om} de {tot})",
                "episódios de política sem nenhum estudo de quartil 1 na camada de literatura",
            ],
            chart_title="Os números impressos do infográfico por veredito, sob uma regra fixada em código",
            note="Descritivo: as especificações foram fixadas após uma passada exploratória. Dados públicos até {date}; nenhum governo recebe nota de mérito.",
        ),
        "es": dict(
            title="Radiografía de Brasil por Gobierno",
            tag="{total} números de un infográfico viral comprobados contra datos públicos: {nao} no se reproducen con la serie primaria y {pct}% de los meses desde 1964 quedan fuera.",
            chips="una regla fijada en código  ·  datos públicos con cadena de hash  ·  sin nota de mérito",
            cards=[
                "de los números impresos no se reproducen con la serie pública primaria del código",
                "de los números impresos coinciden en la precisión impresa; otros {approx} se aproximan",
                "de los meses entre 1964 y {date} que el infográfico deja fuera ({om} de {tot})",
                "episodios de política sin ningún estudio de cuartil 1 en la capa de literatura",
            ],
            chart_title="Los números impresos del infográfico por veredicto, bajo una regla fijada en código",
            note="Descriptivo: las especificaciones se fijaron tras una pasada exploratoria. Datos públicos hasta {date}; ningún gobierno recibe nota de mérito.",
        ),
        "it": dict(
            title="Radiografia del Brasile per Governo",
            tag="{total} numeri di un'infografica virale verificati contro dati pubblici: {nao} non si riproducono con la serie primaria e il {pct}% dei mesi dal 1964 resta fuori.",
            chips="una regola fissata nel codice  ·  dati pubblici con catena di hash  ·  nessun voto di merito",
            cards=[
                "dei numeri stampati non si riproducono con la serie pubblica primaria del codice",
                "dei numeri stampati coincidono alla precisione stampata; altri {approx} si avvicinano",
                "dei mesi dal 1964 al {date} omessi: {om} su {tot}",
                "episodi di politica senza alcuno studio di quartile 1 nel livello di letteratura",
            ],
            chart_title="I numeri stampati dell'infografica per verdetto, con una regola fissata nel codice",
            note="Descrittivo: le specifiche sono state fissate dopo un passaggio esplorativo. Dati pubblici fino al {date}; nessun governo riceve un voto di merito.",
        ),
        "he": dict(
            title="צילום רנטגן של ברזיל לפי ממשלה",
            tag="באינפוגרפיקה ויראלית נבדקו {total} מספרים מול נתונים ציבוריים. {nao} מהם אינם משתחזרים לפי הסדרה הראשית, ו-{pct}% מהחודשים מאז 1964 הושמטו.",
            chips="כלל אחד שנקבע בקוד  ·  נתונים ציבוריים בשרשרת גיבוב  ·  ללא ציון ערך",
            cards=[
                "מהמספרים המודפסים אינם משתחזרים לפי הסדרה הציבורית הראשית שבקוד",
                "מהמספרים המודפסים משתחזרים בדיוק המודפס; עוד {approx} מתקרבים",
                "מהחודשים מ-1964 עד {date} הושמטו: {om} מתוך {tot}",
                "אפיזודות מדיניות ללא מחקר מרביעון 1 בשכבת הספרות",
            ],
            chart_title="המספרים המודפסים באינפוגרפיקה לפי פסיקה, תחת כלל אחד שנקבע בקוד",
            note="תיאורי: המפרטים נקבעו אחרי מעבר חקרני. נתונים ציבוריים עד {date}; אף ממשלה אינה מקבלת ציון ערך.",
        ),
    },
    "cards": [
        {
            "value": lambda f, lang: f"{fmt(f['not_reproduce'], lang)}/{fmt(f['printed'], lang)}",
            "tone": "acc",
        },
        {
            "value": lambda f, lang: f"{fmt(f['reproduce'], lang)}/{fmt(f['printed'], lang)}",
            "tone": "neg",
        },
        {"value": lambda f, lang: fmt(f["share_omitted"], lang, 1) + "%", "tone": "ink"},
        {
            "value": lambda f, lang: (
                f"{fmt(f['episodes_without_q1'], lang)}/{fmt(f['episodes'], lang)}"
            ),
            "tone": "ink",
        },
    ],
    "chart": {
        "decimals": 0,
        "rows": [
            {
                "label": _row(
                    "Match at printed precision",
                    "Batem na precisão impressa",
                    "Coinciden con la precisión impresa",
                    "Coincidono alla precisione stampata",
                    "תואמים בדיוק המודפס",
                ),
                "value": lambda f: f["reproduce"],
                "tone": "neg",
            },
            {
                "label": _row(
                    "Approximate", "Aproximam", "Se aproximan", "Si avvicinano", "מתקרבים"
                ),
                "value": lambda f: f["approximate"],
                "tone": "flat",
            },
            {
                "label": _row(
                    "Do not reproduce",
                    "Não reproduzem",
                    "No se reproducen",
                    "Non si riproducono",
                    "אינם משתחזרים",
                ),
                "value": lambda f: f["not_reproduce"],
                "tone": "acc",
            },
            {
                "label": _row(
                    "Not verified",
                    "Não verificados",
                    "No verificados",
                    "Non verificati",
                    "לא אומתו",
                ),
                "value": lambda f: f["not_verified"],
                "tone": "flat",
            },
        ],
    },
}


def spec_for(facts: dict) -> dict:
    """Return the spec with the chart footnote of each language filled from the facts.

    Parameters
    ----------
    facts : dict
        The output of :func:`measure`.

    Returns
    -------
    dict
        A copy of ``SPEC`` whose chart notes carry the reference date of the data.
    """
    spec = copy.deepcopy(SPEC)
    spec["chart"]["note"] = {
        lang: t["note"].format(**_vars(facts, lang)) for lang, t in SPEC["text"].items()
    }
    return spec


def lab_mark_dark() -> None:
    """Derive ``lab-lockup-dark.png`` from the laboratory's original light mark.

    The black stroke of ``lab-lockup-light.png`` becomes the ink colour of the dark theme; the
    transparency is kept as it is.
    """
    from PIL import Image  # Pillow is already a requirement of the repository (figure tests)

    light = Image.open(OUT / "lab-lockup-light.png").convert("RGBA")
    ink = THEMES["dark"]["ink"]
    red, green, blue = (int(ink[i : i + 2], 16) for i in (1, 3, 5))
    dark = Image.new("RGBA", light.size, (red, green, blue, 0))
    dark.putalpha(light.getchannel("A"))
    dark.save(OUT / "lab-lockup-dark.png", optimize=True)


def main() -> None:
    """Write ``facts.json``, every SVG and the dark laboratory mark next to this file."""
    facts = measure()
    (OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    names = write_all(spec_for(facts), OUT, facts)
    lab_mark_dark()
    print(f"{len(names)} images + facts.json")


if __name__ == "__main__":
    main()
