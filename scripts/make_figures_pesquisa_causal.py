#!/usr/bin/env python3
"""Seis figuras (PNG, um jogo por idioma) do artigo `pesquisa-causal-politicas-brasil`.

Gráfico = código: nenhum número é digitado; tudo
sai dos CSVs de `data/raw` e é conferido por `assert` (soma,
contagem e igualdade com `tabela-por-episodio.md`). Desenho em PIL com supersampling 2x
(o PIL não antialiasa vetor). Todo texto é medido com `getbbox` na Fahkwang real e entra num
registro; `tests/test_pesquisa_causal_figuras.py` roda o medidor sobre o registro (orçamento por vaga, margem,
corte, colisão texto-texto e texto-obstáculo, contraste) e sobre os PNGs (cor verde/vermelha,
render em disco = código). Nada de aleatório: a mesma entrada dá o mesmo PNG.

Paleta por PAPEL (PADRAO-ARTIGO.md §3): OURO = o que o leitor vê primeiro (aqui, "mede sem
ressalva" e os extremos); AZUL = série principal; cinzas = fora da conversa / sem dado.
Verde e vermelho são proibidos: a direção do efeito vai em FORMA + rótulo.

Uso:  python3 scripts/make_figures_pesquisa_causal.py [--lang pt-br|en|es|it|he]   escreve output/figures/pesquisa-causal/<lang>/fig-N.png, figuras.json, preview.png
Textos por idioma em textos/<lang>.py (dict T). Hebraico: Noto Sans Hebrew, direction=rtl e layout espelhado
(a fig. 6 espelha só título, subtítulo e rodapé: o eixo do tempo continua da esquerda para a direita).
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
import sys
from collections import Counter, defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- caminhos e constantes
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
LANG, RTL, T = "pt-br", False, {}
SAIDA = RAIZ / "output" / "figures" / "pesquisa-causal" / "pt-br"


def configurar(lang: str) -> None:
    """Carrega os textos do idioma; só mexe em estado de módulo aqui."""
    global LANG, RTL, T, SAIDA
    spec = importlib.util.spec_from_file_location(
        "textos_" + lang.replace("-", "_"), AQUI / "textos_pesquisa_causal" / f"{lang}.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    LANG, RTL, T, SAIDA = (
        lang,
        lang == "he",
        mod.T,
        RAIZ / "output" / "figures" / "pesquisa-causal" / lang,
    )
    NOMES.clear()
    NOMES.update(T["nomes"])
    base = importlib.util.spec_from_file_location(
        "textos_base", AQUI / "textos_pesquisa_causal" / "pt-br.py"
    )
    bm = importlib.util.module_from_spec(base)
    base.loader.exec_module(bm)
    faltam = set(bm.T) - set(T)
    sobram = set(T) - set(bm.T)
    assert not faltam and not sobram, (
        f"textos/{lang}.py: faltam {sorted(faltam)}; sobram {sorted(sobram)}"
    )
    assert sorted(T["nomes"]) == sorted(bm.T["nomes"]), (
        "nomes de episódio: chaves diferentes do pt-br"
    )
    for k, v in bm.T.items():
        if isinstance(v, list):
            assert len(T[k]) == len(v), f"textos/{lang}.py: '{k}' deve ter {len(v)} itens"


FONTES = RAIZ / "assets" / "fonts"
LIT = RAIZ / "data" / "raw" / "literatura-fase3"
CUS = RAIZ / "data" / "raw" / "custeio-fase3" / "resultado"
SITE = "ulissesflores.com/artigos/pesquisa-causal-politicas-brasil"

W, M, HMAX, SS = 1760, 56, 1500, 2
TIT, TIT_PITCH = 36, 46  # título da figura (34-40 px)
TXT_MIN = 24  # texto de dado mínimo

# ------------------------------------------------------------------------------ ORÇAMENTO
# Máximo, em px MEDIDOS na Fahkwang, por vaga de texto. O medidor reprova qualquer texto
# desenhado que passe do orçamento da sua vaga (e qualquer vaga sem orçamento declarado).
ORCAMENTO = {
    "titulo": 1648,
    "rodape": 1648,
    # fig 1
    "f1.rotulo_prato": 540,
    "f1.efeito": 400,
    "f1.legenda": 560,
    # fig 2
    "f2.badge": 130,
    "f2.nivel": 880,
    "f2.como": 880,
    "f2.estudo": 880,
    "f2.numero": 90,
    "f2.contagem": 220,
    "f2.nota": 1648,
    # fig 3
    "f3.cab": 360,
    "f3.nome": 500,
    "f3.celula": 330,
    "f3.legenda": 1648,
    # fig 4
    "f4.painel": 500,
    "f4.n": 500,
    "f4.dir": 190,
    "f4.conta": 46,
    "f4.legenda": 800,
    "f4.nota": 1648,
    # fig 5
    "f5.cab": 160,
    "f5.nome": 560,
    "f5.nota": 840,
    "f5.legenda": 1648,
    # fig 6
    "f6.faixa": 205,
    "f6.eixo": 100,
    "f6.valor": 100,
    "f6.ano": 100,
    "f6.anot": 150,
    "f6.painel": 900,
    "f6.ponto": 150,
    "f6.legenda": 1000,
    "f6.sub": 1648,
}


def hexc(s: str) -> tuple[int, int, int]:
    return tuple(int(s[i : i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


BG = hexc("#14191f")
TXT = hexc("#e5e7eb")
OURO = hexc("#a48f65")
OURO_CL = hexc("#c4ad7f")
AZUL = hexc("#60a5fa")
CZ_MED = hexc("#64748b")
CZ_ESC = hexc("#3f3f46")
CZ_TXT = hexc("#a1a1aa")
FAIXA = (27, 34, 43)
CARTAO = (28, 35, 44)
AZUL_MEIO = (58, 95, 137)
SEPARA = (63, 63, 70)

# ----------------------------------------------------------------------------------- fontes
_FC: dict = {}


def fonte(tam: int, neg: bool = False) -> ImageFont.FreeTypeFont:
    k = (tam, neg, RTL)
    if k not in _FC:
        if RTL:
            f = ImageFont.truetype(str(FONTES / "NotoSansHebrew.ttf"), tam * SS)
            f.set_variation_by_axes(
                [700 if neg else 400, 100]
            )  # fonte variável: sem o eixo, o negrito sai regular
            _FC[k] = f
        else:
            arq = "Fahkwang-Bold.ttf" if neg else "Fahkwang-Regular.ttf"
            _FC[k] = ImageFont.truetype(str(FONTES / arq), tam * SS)
    return _FC[k]


def kw() -> dict:
    return {"direction": "rtl"} if RTL else {}


def larg(s: str, tam: int, neg: bool = False) -> float:
    b = fonte(tam, neg).getbbox(s, **kw())
    return (b[2] - b[0]) / SS


def quebrar(s: str, tam: int, neg: bool, maxw: float) -> list[str]:
    linhas, atual = [], ""
    for p in s.split():
        t = (atual + " " + p).strip()
        if larg(t, tam, neg) <= maxw or not atual:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    linhas.append(atual)
    return linhas


def lum(c) -> float:
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contraste(a, b) -> float:
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def vmed(x: float, casas: int = 2) -> str:
    # meio para cima sobre o valor publicado (f"{2.795:.2f}" daria 2,79 por causa do ponto flutuante)
    q = Decimal(repr(x)).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    return f"{q:.{casas}f}".replace(".", T["dec"])


# ------------------------------------------------------------------------------------ tela
class Tela:
    """Canvas com coordenadas lógicas (px finais); desenha a 2x e reduz no fim."""

    def __init__(self, fig: int):
        self.fig = fig
        self.img = Image.new("RGB", (W * SS, HMAX * SS), BG)
        self.d = ImageDraw.Draw(self.img)
        self.textos: list[dict] = []
        self.obst: list[tuple[str, tuple[float, float, float, float]]] = []
        self.cores: set = set()
        self.h = HMAX
        self.esp = RTL  # espelha a geometria (fig. 6 liga e desliga por trecho)

    def mx(self, x):
        return W - x if self.esp else x

    def _c(self, c):
        if c is not None:
            self.cores.add(tuple(c))
        return c

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=0, r=0):
        self._c(fill), self._c(outline)
        if self.esp:
            x0, x1 = W - x1, W - x0
        box = [x0 * SS, y0 * SS, x1 * SS, y1 * SS]
        if r:
            self.d.rounded_rectangle(
                box, radius=r * SS, fill=fill, outline=outline, width=int(w * SS)
            )
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=int(w * SS))

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, w=0):
        self._c(fill), self._c(outline)
        if self.esp:
            x0, x1 = W - x1, W - x0
        self.d.ellipse(
            [x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill, outline=outline, width=int(w * SS)
        )

    def poly(self, pts, fill=None, outline=None, w=0):
        self._c(fill), self._c(outline)
        self.d.polygon(
            [(self.mx(x) * SS, y * SS) for x, y in pts],
            fill=fill,
            outline=outline,
            width=int(w * SS),
        )

    def line(self, pts, cor, w=2):
        self._c(cor)
        self.d.line(
            [(self.mx(x) * SS, y * SS) for x, y in pts], fill=cor, width=int(w * SS), joint="curve"
        )

    def tracejado(self, p0, p1, cor, w=2, dash=9, gap=6):
        (x0, y0), (x1, y1) = p0, p1
        L = math.hypot(x1 - x0, y1 - y0)
        if L == 0:
            return
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        pos = 0.0
        while pos < L:
            b = min(pos + dash, L)
            self.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * b, y0 + uy * b)], cor, w)
            pos += dash + gap

    def rect_tracejado(self, x0, y0, x1, y1, cor, w=2, dash=9, gap=6):
        self.tracejado((x0, y0), (x1, y0), cor, w, dash, gap)
        self.tracejado((x1, y0), (x1, y1), cor, w, dash, gap)
        self.tracejado((x1, y1), (x0, y1), cor, w, dash, gap)
        self.tracejado((x0, y1), (x0, y0), cor, w, dash, gap)

    def elipse_tracejada(self, cx, cy, rx, ry, cor, w=3, on=8, off=5):
        passo = math.pi / 360
        pts, t, ligado, acum = [], 0.0, True, 0.0
        ant = (cx + rx, cy)
        while t <= 2 * math.pi + passo:
            p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
            acum += math.hypot(p[0] - ant[0], p[1] - ant[1])
            if ligado:
                pts.append(p)
            if acum >= (on if ligado else off):
                if ligado and len(pts) > 1:
                    self.line(pts, cor, w)
                pts, acum, ligado = [], 0.0, not ligado
                if ligado:
                    pts = [p]
            ant = p
            t += passo
        if ligado and len(pts) > 1:
            self.line(pts, cor, w)

    # -- texto medido
    def texto(self, vaga, x, y, s, tam, cor, neg=False, a="lm", fundo=BG, caixa=None, ltr=False):
        assert vaga in ORCAMENTO, f"vaga sem orçamento declarado: {vaga}"
        self._c(cor)
        f = fonte(tam, neg)
        if (
            self.esp
        ):  # coordenadas lógicas (esquerda->direita) viram as espelhadas; a âncora troca de lado
            a = a.replace("l", "R").replace("r", "l").replace("R", "r")
            if caixa:
                caixa = (W - caixa[2], caixa[1], W - caixa[0], caixa[3])
        xy = (self.mx(x) * SS, y * SS)
        k = (
            {"direction": "ltr"} if (ltr and RTL) else kw()
        )  # sequência de números ("12 / 3 / 1") lê da esquerda para a direita
        self.d.text(xy, s, font=f, fill=cor, anchor=a, **k)
        b = self.d.textbbox(xy, s, font=f, anchor=a, **k)
        self.textos.append(
            dict(
                fig=self.fig,
                vaga=vaga,
                texto=s,
                tam=tam,
                neg=neg,
                cor=cor,
                fundo=fundo,
                x0=b[0] / SS,
                y0=b[1] / SS,
                x1=b[2] / SS,
                y1=b[3] / SS,
                caixa=caixa,
            )
        )
        # devolve a borda direita LÓGICA (a que o código usa para encadear legendas da esquerda para a direita)
        return (W - b[0] / SS if self.esp else b[2] / SS), b[3] / SS

    def obstaculo(self, nome, x0, y0, x1, y1):
        if self.esp:
            x0, x1 = W - x1, W - x0
        self.obst.append((nome, (x0, y0, x1, y1)))

    # -- blocos fixos
    def titulo(self, s: str) -> float:
        linhas = quebrar(s, TIT, True, ORCAMENTO["titulo"])
        if len(linhas) == 2:  # duas linhas equilibradas, sem palavra órfã
            pal = s.split()
            melhor = min(
                range(1, len(pal)),
                key=lambda k: max(
                    larg(" ".join(pal[:k]), TIT, True), larg(" ".join(pal[k:]), TIT, True)
                ),
            )
            linhas = [" ".join(pal[:melhor]), " ".join(pal[melhor:])]
        for i, ln in enumerate(linhas):
            self.texto("titulo", M, M + TIT_PITCH * i + TIT_PITCH / 2, ln, TIT, TXT, neg=True)
        return M + TIT_PITCH * len(linhas) + 14

    def fechar(self, y_fim: float, procedencia: str):
        ys = y_fim + 24
        self.line([(M, ys), (W - M, ys)], SEPARA, 1)
        y = ys + 24
        for ln in quebrar(T["proc_prefixo"] + procedencia, TXT_MIN, False, ORCAMENTO["rodape"]):
            self.texto("rodape", M, y, ln, TXT_MIN, CZ_TXT)
            y += 32
        self.texto("rodape", M, y, SITE, TXT_MIN, CZ_TXT)
        self.h = int(math.ceil(y + 14 + M))
        assert self.h <= HMAX, f"fig {self.fig}: altura {self.h} > {HMAX}"
        self.img = self.img.crop((0, 0, W * SS, self.h * SS))

    def final(self) -> Image.Image:
        return self.img.resize((W, self.h), Image.LANCZOS)


def grao_pts(cx, cy, ang, a=12.0, b=5.0, n=16):
    """Grão de arroz: elipse alongada e girada, como polígono (o PIL não gira elipse)."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(n):
        th = 2 * math.pi * k / n
        ex, ey = a * math.cos(th), b * math.sin(th)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return pts


def forma(t: Tela, tipo: str, cx, cy, r, cor):
    """Direção do efeito por FORMA, nunca por cor semântica."""
    if tipo == "melhora":
        t.poly([(cx, cy - r), (cx + r, cy + r * 0.8), (cx - r, cy + r * 0.8)], fill=cor)
    elif tipo == "piora":
        t.poly([(cx, cy + r), (cx + r, cy - r * 0.8), (cx - r, cy - r * 0.8)], fill=cor)
    elif tipo == "misto":
        t.poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=cor)
    elif tipo == "discordante":
        t.poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=cor, w=3)
    elif tipo == "nulo":
        t.ellipse(cx - r, cy - r, cx + r, cy + r, fill=cor)
    else:  # nao_aplicavel
        t.rect(cx - r * 0.75, cy - r * 0.75, cx + r * 0.75, cy + r * 0.75, fill=cor)


# ------------------------------------------------------------------------------------ dados
def ler(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


NOMES: dict = {}  # nomes curtos (rótulo, não dado) do idioma; preenchido por configurar(); chaves conferidas contra episodios.csv
CAMADAS = [
    ("q1", None, "codificado.csv"),
    ("c2", None, "codificado-camada2.csv"),
    ("c3", None, "codificado-camada3.csv"),
]  # o 2o elemento é reservado: o nome da camada vem de T["f3_camadas"]


def carregar():
    D: dict = {}
    eps = {r["numero"].zfill(2): r["episodio"] for r in ler(LIT / "series/emenda11/episodios.csv")}
    assert sorted(eps) == [f"{i:02d}" for i in range(1, 28)], "episodios.csv deve ter 01..27"
    assert set(NOMES) == set(eps) | {"28"}, "NOMES deve cobrir 01..28"
    D["eps"] = eps
    cod = {cam: ler(LIT / "codificacao-forca" / arq) for cam, _, arq in CAMADAS}
    D["cod"] = cod
    cel: dict = {}  # (camada, episódio) -> (entraram, sim, parcial)
    for cam in cod:
        por = defaultdict(list)
        for r in cod[cam]:
            for k, v in r.items():
                if k.startswith("mede_") and v:
                    por[k[5:].zfill(2)].append(v)
        for ep in NOMES:
            lst = por.get(ep, [])
            cel[(cam, ep)] = (len(lst), lst.count("sim"), lst.count("parcial"))
    D["cel"] = cel
    # igualdade com tabela-por-episodio.md, a fonte que o texto cita
    tab = {}
    for ln in (
        (LIT / "tabela-final/tabela-por-episodio.md").read_text(encoding="utf-8").splitlines()
    ):
        m = re.match(r"\| (\d\d) .*?\| (?:.*?) \| (\S.*?) \| (\S.*?) \| (\S.*?) \|$", ln)
        if m:
            tab[m.group(1)] = m.groups()[1:]
    assert len(tab) == 28, f"tabela-por-episodio.md: {len(tab)} linhas"
    for ep in NOMES:
        for j, (cam, _, _) in enumerate(CAMADAS):
            esperado = tab[ep][j].strip()
            if esperado == "-":
                assert cam == "c3" and ep not in ("18", "24", "28") and cel[(cam, ep)][0] == 0, (
                    cam,
                    ep,
                )
                continue
            e, s, p = (int(x) for x in esperado.split("/"))
            assert cel[(cam, ep)] == (e, s, p), (cam, ep, cel[(cam, ep)], esperado)
    # asserts do briefing (periódicos, episódios 1..27)
    q1 = [cel[("q1", f"{i:02d}")] for i in range(1, 28)]
    zeros = sum(1 for e, s, p in q1 if e == 0)
    sem_medir = sum(1 for e, s, p in q1 if e > 0 and s == 0 and p == 0)
    medem = sum(1 for e, s, p in q1 if s + p > 0)
    com_sim = sum(1 for e, s, p in q1 if s > 0)
    assert (zeros, sem_medir, medem, com_sim) == (10, 10, 7, 4), (zeros, sem_medir, medem, com_sim)
    assert zeros + sem_medir + medem == 27
    # fig 2: níveis dos 43 estudos de periódico
    niv = Counter(r["nivel"] for r in cod["q1"])
    assert len(cod["q1"]) == 43 and [niv[str(i)] for i in (1, 2, 3, 4)] == [12, 9, 6, 16], niv
    D["niveis"] = [niv[str(i)] for i in (1, 2, 3, 4)]
    # fig 4: estudos que medem (sim ou parcial em algum episódio), por camada
    est = {}
    for cam in cod:
        lst = []
        for r in cod[cam]:
            v = [x for k, x in r.items() if k.startswith("mede_") and x]
            if "sim" in v:
                lst.append(("sim", r["direcao"]))
            elif "parcial" in v:
                lst.append(("parcial", r["direcao"]))
        est[cam] = lst
    assert [len(est[c]) for c in ("q1", "c2", "c3")] == [17, 4, 5], [len(est[c]) for c in est]
    assert sum(len(v) for v in est.values()) == 26
    D["estudos"] = est
    # fig 5: alavancas
    rows = ler(LIT / "alavancas/alavancas.csv")
    assert len(rows) == 124
    norm = {"Judiciario": "Judiciário", "Estados e municipios": "Estados e municípios"}
    ok, sem = defaultdict(set), defaultdict(set)
    nsem = 0
    for r in rows:
        ep = r["episodio"].split()[0].zfill(2)
        ds = [norm.get(d.strip(), d.strip()) for d in r["decisor"].split(";")]
        if r["ato_ou_norma"].strip() == "sem base verificada":
            nsem += 1
            sem[ep].update(ds)
        else:
            ok[ep].update(ds)
    assert nsem == 4 and sorted(set(ok) | set(sem)) == sorted(NOMES), (
        nsem,
        sorted(set(ok) | set(sem)),
    )
    assert ok["13"] == {"Congresso"} and not sem["13"], ok["13"]
    D["ok"], D["sem"] = ok, sem
    # fig 6: custeio
    real = {int(r["ano"]): r for r in ler(CUS / "real-por-ano.csv")}
    peso = {int(r["ano"]): r for r in ler(CUS / "peso-por-ano.csv")}
    assert sorted(real) == sorted(peso) == list(range(2013, 2027))
    for a, r in real.items():
        assert (
            abs(float(r["cartoes_R$bi"]) + float(r["viagens_R$bi"]) - float(r["custeio_R$bi"]))
            < 0.0015
        ), a
    cheios = [a for a in real if int(real[a]["meses"]) == 12 and float(real[a]["viagens_R$bi"]) > 0]
    assert cheios == list(range(2014, 2026)) and int(real[2026]["meses"]) == 7
    assert float(real[2013]["viagens_R$bi"]) == 0.0
    razao = {a: float(peso[a]["razao_total_pct"]) for a in peso}
    assert max(cheios, key=lambda a: razao[a]) == 2014 and abs(razao[2014] - 0.1474) < 1e-9
    assert min(cheios, key=lambda a: razao[a]) == 2020 and abs(razao[2020] - 0.0320) < 1e-9
    cus = {a: float(real[a]["custeio_R$bi"]) for a in real}
    assert min(cheios, key=lambda a: cus[a]) == 2020 and max(cheios, key=lambda a: cus[a]) == 2014
    for rotulo, anos, alvo in (
        ("Dilma 2/Temer", range(2015, 2019), 8.59),
        ("Bolsonaro", range(2019, 2023), 6.05),
        ("Lula 3", range(2023, 2027), 9.65),
        ("Dilma 1 (2014)", [2014], 3.00),
    ):
        assert abs(sum(cus[a] for a in anos) - alvo) < 0.006, rotulo  # soma = tabela do texto
    D["cus"], D["razao"] = cus, razao
    return D


# ----------------------------------------------------------------------------------- fig 1
def fig1(D, neg=False) -> Tela:
    t = Tela(1)
    y = t.titulo(T["f1_titulo"])
    cy, rx, ry = y + 190, 270, 130
    cxs = (380, 1380)
    # monte de arroz: espiral de Vogel + jitter de um LCG fixo (determinístico, idêntico nos dois pratos)
    estado = [20261030]

    def u() -> float:
        estado[0] = (1103515245 * estado[0] + 12345) & 0x7FFFFFFF
        return estado[0] / 0x7FFFFFFF

    GOLD, N = 2.399963229728653, 420
    grao = []
    for i in range(N):
        r = math.sqrt((i + 0.5) / N)
        gx = r * 190 * math.cos(i * GOLD) + (u() - 0.5) * 12
        gy = -6 + r * 80 * math.sin(i * GOLD) + (u() - 0.5) * 7
        grao.append(
            (i, gx, gy, u() * math.pi, (TXT, (210, 214, 221), (188, 194, 204))[int(u() * 3)])
        )
    grao.sort(key=lambda g: g[2])
    for k, cx in enumerate(cxs):
        t.ellipse(
            cx - rx,
            cy - ry,
            cx + rx,
            cy + ry,
            fill=(44, 52, 62),
            outline=AZUL if k == 0 else None,
            w=4 if k == 0 else 0,
        )
        if k == 1:
            t.elipse_tracejada(cx, cy, rx, ry, CZ_TXT, w=4)
        t.ellipse(cx - 220, cy - 100, cx + 220, cy + 100, fill=(30, 37, 46), outline=SEPARA, w=2)
        for i, dx, dy, ang, cor in grao:
            t.poly(grao_pts(cx + dx, cy + dy, ang), fill=cor, outline=(120, 128, 140), w=1)
        if k == 0:
            for i, dx, dy, ang, cor in grao:
                if i % 9 == 4:
                    t.poly(
                        [
                            (cx + dx, cy + dy - 9),
                            (cx + dx + 9, cy + dy),
                            (cx + dx, cy + dy + 9),
                            (cx + dx - 9, cy + dy),
                        ],
                        fill=OURO_CL,
                        outline=BG,
                        w=1,
                    )
        t.obstaculo(f"prato{k}", cx - rx, cy - ry, cx + rx, cy + ry)
    yl = cy + ry + 34
    t.texto("f1.rotulo_prato", cxs[0], yl, T["f1_com"], 32, AZUL, neg=True, a="mm")
    lin_dir = quebrar(T["f1_sem"], 32, True, ORCAMENTO["f1.rotulo_prato"])
    for i, ln in enumerate(lin_dir):
        t.texto("f1.rotulo_prato", cxs[1], yl + 40 * i, ln, 32, TXT, neg=True, a="mm")
    xa, xb, ya = cxs[0] + rx + 40, cxs[1] - rx - 40, cy + 30
    t.line([(xa + 4, ya), (xb - 4, ya)], OURO_CL, 6)
    t.poly([(xa - 6, ya), (xa + 30, ya - 20), (xa + 30, ya + 20)], fill=OURO_CL)
    t.poly([(xb + 6, ya), (xb - 30, ya - 20), (xb - 30, ya + 20)], fill=OURO_CL)
    t.obstaculo("seta", xa - 6, ya - 20, xb + 6, ya + 20)
    mx = (xa + xb) / 2
    t.texto("f1.efeito", mx, cy - 52, T["f1_efeito1"], 30, OURO_CL, neg=True, a="mm")
    t.texto("f1.efeito", mx, cy - 14, T["f1_efeito2"], 30, OURO_CL, neg=True, a="mm")
    yg = yl + 40 * (len(lin_dir) - 1) + 80
    cx0 = M + 12
    t.poly([(cx0, yg - 9), (cx0 + 9, yg), (cx0, yg + 9), (cx0 - 9, yg)], fill=OURO_CL)
    t.texto("f1.legenda", cx0 + 28, yg, T["f1_leg_sal"], TXT_MIN, TXT)
    cx1 = M + 640
    t.poly(grao_pts(cx1, yg, 0.0), fill=TXT, outline=(120, 128, 140), w=1)
    t.texto("f1.legenda", cx1 + 28, yg, T["f1_leg_arroz"], TXT_MIN, TXT)
    t.fechar(yg + 24, T["f1_proc"])
    return t


# ----------------------------------------------------------------------------------- fig 2
def fig2(D, neg=False) -> Tela:
    t = Tela(2)
    y = t.titulo(T["f2_titulo"])
    t.texto("f2.nota", M, y + 14, T["f2_nota"], TXT_MIN, CZ_TXT)
    y += 52
    cores = [(OURO, BG), (AZUL, BG), (AZUL_MEIO, TXT), (CZ_ESC, TXT)]
    niveis = [(*T["f2_niveis"][i], *cores[i]) for i in range(4)]
    ch, gap, bw = 176, 18, 150
    for i, (nome, como, estudo, cor, ctx) in enumerate(niveis):
        x0, y0 = M + i * 70, y + i * (ch + gap)
        x1 = W - M
        t.rect(x0, y0, x1, y0 + ch, fill=CARTAO, outline=cor if i < 3 else CZ_MED, w=3)
        t.rect(x0, y0, x0 + bw, y0 + ch, fill=cor)
        cx_b = (x0, y0, x0 + bw, y0 + ch)
        t.texto(
            "f2.badge",
            x0 + bw / 2,
            y0 + 44,
            T["f2_badge"],
            26,
            ctx,
            neg=True,
            a="mm",
            fundo=cor,
            caixa=cx_b,
        )
        t.texto(
            "f2.numero",
            x0 + bw / 2,
            y0 + 112,
            str(i + 1),
            72,
            ctx,
            neg=True,
            a="mm",
            fundo=cor,
            caixa=cx_b,
        )
        tx = x0 + bw + 28
        t.texto(
            "f2.nivel", tx, y0 + 38, nome, 32, OURO_CL if i == 0 else TXT, neg=True, fundo=CARTAO
        )
        t.texto("f2.como", tx, y0 + 90, como, TXT_MIN, TXT, fundo=CARTAO)
        t.texto(
            "f2.estudo", tx, y0 + 134, estudo, TXT_MIN, OURO_CL if i == 0 else AZUL, fundo=CARTAO
        )
        cx = x1 - 336
        n = D["niveis"][i]
        t.texto(
            "f2.numero", cx, y0 + 52, str(n), 56, OURO_CL if i == 0 else TXT, neg=True, fundo=CARTAO
        )
        t.texto("f2.contagem", cx + 104, y0 + 52, T["f2_de43"], TXT_MIN, TXT, fundo=CARTAO)
        t.rect(cx, y0 + 112, cx + 300, y0 + 136, fill=SEPARA)
        t.rect(
            cx, y0 + 112, cx + 300 * n / 43, y0 + 136, fill=cor if i < 3 else CZ_MED
        )  # barra na escala de 43 estudos, a mesma do rótulo
    yf = y + 4 * ch + 3 * gap + 6
    t.fechar(yf, T["f2_proc"])
    return t


# ----------------------------------------------------------------------------------- fig 3
def fig3(D, neg=False) -> Tela:
    t = Tela(3)
    y = t.titulo(T["f3_titulo"])
    nomec, rowh = 520, 36
    colw = (W - 2 * M - nomec) / 3
    xs = [M + nomec + colw * j for j in range(3)]
    yh = y + 20
    for j in range(3):
        t.texto("f3.cab", xs[j] + colw / 2, yh, T["f3_camadas"][j], TXT_MIN, TXT, neg=True, a="mm")
    y0 = yh + 30
    for i, ep in enumerate(sorted(NOMES)):
        yr = y0 + i * rowh
        fundo = FAIXA if i % 2 == 0 else BG
        if i % 2 == 0:
            t.rect(M, yr, W - M, yr + rowh, fill=FAIXA)
        nome = f"{ep} {NOMES[ep]}"
        if neg and ep == "13":  # defeito deliberado do teste negativo
            nome += " (rótulo alongado de propósito para reprovar o medidor)"
        t.texto("f3.nome", M + 8, yr + rowh / 2, nome, TXT_MIN, TXT, fundo=fundo)
        for j, (cam, _, _) in enumerate(CAMADAS):
            cx0, cx1, cy0, cy1 = xs[j] + 8, xs[j] + colw - 8, yr + 3, yr + rowh - 3
            e, s, p = D["cel"][(cam, ep)]
            if cam == "c3" and ep not in ("18", "24", "28"):
                t.texto(
                    "f3.celula",
                    (cx0 + cx1) / 2,
                    yr + rowh / 2,
                    "—",
                    TXT_MIN,
                    CZ_TXT,
                    a="mm",
                    fundo=fundo,
                    caixa=(cx0, cy0, cx1, cy1),
                )
                continue
            if e == 0:
                t.rect_tracejado(cx0, cy0, cx1, cy1, CZ_MED, w=2)
                continue
            if s >= 1:
                fill, tc = OURO, BG
            elif p >= 1:
                fill, tc = AZUL, BG
            else:
                fill, tc = CZ_ESC, TXT
            t.rect(cx0, cy0, cx1, cy1, fill=fill, r=5)
            t.texto(
                "f3.celula",
                (cx0 + cx1) / 2,
                yr + rowh / 2,
                f"{e} / {s} / {p}",
                TXT_MIN,
                tc,
                neg=True,
                a="mm",
                fundo=fill,
                caixa=(cx0, cy0, cx1, cy1),
            )
    yb = y0 + 28 * rowh + 26
    t.texto("f3.legenda", M, yb, T["f3_leg"], TXT_MIN, TXT)
    yb += 36
    x = M
    it = T["f3_itens"]
    for fill, nome, trac in (
        (OURO, it[0], False),
        (AZUL, it[1], False),
        (CZ_ESC, it[2], False),
        (None, it[3], True),
    ):
        if trac:
            t.rect_tracejado(x, yb - 10, x + 40, yb + 10, CZ_MED, w=2)
        else:
            t.rect(x, yb - 10, x + 40, yb + 10, fill=fill, r=4)
        x = t.texto("f3.legenda", x + 52, yb, nome, TXT_MIN, TXT)[0] + 40
    t.fechar(yb + 20, T["f3_proc"])
    return t


# ----------------------------------------------------------------------------------- fig 4
def fig4(D, neg=False) -> Tela:
    t = Tela(4)
    y = t.titulo(T["f4_titulo"])
    t.texto("f4.nota", M, y + 14, T["f4_nota"], TXT_MIN, CZ_TXT)
    y += 60
    chaves = ["melhora", "piora", "misto", "discordante", "nulo", "nao_aplicavel"]
    direcoes = list(zip(chaves, T["f4_dir"]))
    gap = 32
    pw = (W - 2 * M - 2 * gap) / 3
    rowh = 84
    unit, pitch, ncol = 28, 36, 7
    ph = 76 + rowh * 6 + 12
    for j, (cam, _, _) in enumerate(CAMADAS):
        px = M + j * (pw + gap)
        lst = D["estudos"][cam]
        t.rect(px, y, px + pw, y + ph, fill=CARTAO, outline=SEPARA, w=2)
        t.texto("f4.painel", px + 16, y + 26, T["f4_paineis"][j], 28, TXT, neg=True, fundo=CARTAO)
        t.texto(
            "f4.n",
            px + 16,
            y + (30 if neg else 58),
            T["f4_n"].format(n=len(lst)),
            TXT_MIN,
            CZ_TXT,
            fundo=CARTAO,
        )
        cont = Counter(d for _, d in lst)
        assert set(cont) <= {k for k, _ in direcoes}, set(cont)
        for k, (chave, rot) in enumerate(direcoes):
            yr = y + 76 + k * rowh + rowh / 2 + 4
            gris = chave == "nao_aplicavel"
            forma(t, chave, px + 30, yr, 12, CZ_TXT if gris else TXT)
            t.texto("f4.dir", px + 54, yr, rot, TXT_MIN, CZ_TXT if gris else TXT, fundo=CARTAO)
            its = sorted([m for m, d in lst if d == chave], key=lambda m: 0 if m == "sim" else 1)
            for q, m in enumerate(its):
                ux = px + 232 + (q % ncol) * pitch + unit / 2
                uy = yr + (q // ncol) * pitch - (pitch / 2 if len(its) > ncol else 0)
                forma(t, chave, ux, uy, unit / 2, OURO if m == "sim" else AZUL)
            t.texto(
                "f4.conta", px + pw - 16, yr, str(len(its)), 28, TXT, neg=True, a="rm", fundo=CARTAO
            )
    yb = y + ph + 34
    x = M
    for cor, nome in ((OURO, T["f4_leg_ouro"]), (AZUL, T["f4_leg_azul"])):
        forma(t, "misto", x + 10, yb, 10, cor)
        x = t.texto("f4.legenda", x + 30, yb, nome, TXT_MIN, TXT)[0] + 44
    t.texto("f4.legenda", x, yb, T["f4_leg_dir"], TXT_MIN, TXT)
    t.fechar(yb + 20, T["f4_proc"])
    return t


# ----------------------------------------------------------------------------------- fig 5

DECISORES_CHAVE = [
    "Congresso",
    "Executivo federal",
    "Banco Central",
    "Judiciário",
    "Estados e municípios",
    "Mundo (choque externo)",
]


def fig5(D, neg=False) -> Tela:
    t = Tela(5)
    y = t.titulo(T["f5_titulo"])
    DECISORES = T["f5_decisores"]
    nomec, colw, rowh = 600, 168, 35
    xs = [M + nomec + colw * j for j in range(6)]
    yh = y + 12
    for j, d in enumerate(DECISORES):
        for k, ln in enumerate(quebrar(d, TXT_MIN, True, ORCAMENTO["f5.cab"])):
            t.texto(
                "f5.cab", xs[j] + colw / 2, yh + 14 + 30 * k, ln, TXT_MIN, TXT, neg=True, a="mm"
            )
    y0 = yh + 100
    for i, ep in enumerate(sorted(NOMES)):
        yr = y0 + i * rowh
        dest = ep == "13"
        fundo = FAIXA if i % 2 == 0 else BG
        if i % 2 == 0:
            t.rect(M, yr, W - M, yr + rowh, fill=FAIXA)
        if dest:
            t.rect(M, yr, W - M, yr + rowh, outline=OURO_CL, w=2)
        t.texto(
            "f5.nome",
            M + 8,
            yr + rowh / 2,
            f"{ep} {NOMES[ep]}",
            TXT_MIN,
            OURO_CL if dest else TXT,
            neg=dest,
            fundo=fundo,
        )
        for j, d in enumerate(DECISORES):
            x0, x1, y_0, y_1 = xs[j] + 6, xs[j] + colw - 6, yr + 4, yr + rowh - 4
            dk = DECISORES_CHAVE[j]
            tem, sem = dk in D["ok"][ep], dk in D["sem"][ep]
            if tem:
                t.rect(x0, y_0, x1, y_1, fill=OURO if dest else AZUL, r=5)
                if sem:
                    t.rect_tracejado(x0 - 3, y_0 - 3, x1 + 3, y_1 + 3, TXT, w=2, dash=7, gap=5)
            elif sem:
                t.rect_tracejado(x0, y_0, x1, y_1, TXT, w=2, dash=7, gap=5)
        if dest:
            t.texto(
                "f5.nota",
                xs[1] + 6,
                yr + rowh / 2,
                T["f5_nota13"],
                TXT_MIN,
                OURO_CL,
                fundo=fundo,
                caixa=(xs[1], yr, W - M, yr + rowh),
            )
    yb = y0 + 28 * rowh + 30
    x = M
    t.rect(x, yb - 10, x + 40, yb + 10, fill=AZUL, r=4)
    x = t.texto("f5.legenda", x + 52, yb, T["f5_leg1"], TXT_MIN, TXT)[0] + 40
    t.rect_tracejado(x, yb - 10, x + 40, yb + 10, TXT, w=2, dash=7, gap=5)
    x = t.texto("f5.legenda", x + 52, yb, T["f5_leg2"], TXT_MIN, TXT)[0] + 40
    t.rect(x, yb - 10, x + 40, yb + 10, fill=OURO, r=4)
    t.texto("f5.legenda", x + 52, yb, T["f5_leg3"], TXT_MIN, TXT)
    t.texto("f5.legenda", M, yb + 36, T["f5_nota_mundo"], TXT_MIN, CZ_TXT)
    t.fechar(yb + 56, T["f5_proc"])
    return t


# ----------------------------------------------------------------------------------- fig 6
def fig6(D, neg=False) -> Tela:
    t = Tela(6)
    y = t.titulo(T["f6_titulo"])
    t.texto("f6.sub", M, y + 14, T["f6_sub"], TXT_MIN, CZ_TXT)
    t.esp = False  # corpo do gráfico: o eixo do tempo corre da esquerda para a direita em todos os idiomas
    anos = list(range(2013, 2027))
    px0, px1 = M + 110, W - M
    pitch = (px1 - px0) / len(anos)
    cx = {a: px0 + (i + 0.5) * pitch for i, a in enumerate(anos)}
    yb_top = y + 56
    p1_t, p1_b = yb_top + 150, yb_top + 150 + 300
    p2_t, p2_b = p1_b + 96, p1_b + 96 + 250
    anos_m = [(2013, 2014), (2015, 2018), (2019, 2022), (2023, 2026)]
    mand = [(*T["f6_mand"][k], *anos_m[k]) for k in range(4)]
    for k, (nm, per, extra, a0, a1) in enumerate(mand):
        bx0, bx1 = px0 + (a0 - 2013) * pitch, px0 + (a1 - 2013 + 1) * pitch
        if k % 2 == 0:
            t.rect(bx0, yb_top, bx1, p2_b + 8, fill=FAIXA)
        if k > 0:
            t.line([(bx0, yb_top), (bx0, p2_b + 8)], SEPARA, 2)
        fundo = FAIXA if k % 2 == 0 else BG
        t.texto(
            "f6.faixa",
            (bx0 + bx1) / 2,
            yb_top + 20,
            nm,
            TXT_MIN,
            TXT,
            neg=True,
            a="mm",
            fundo=fundo,
        )
        t.texto("f6.faixa", (bx0 + bx1) / 2, yb_top + 52, per, TXT_MIN, CZ_TXT, a="mm", fundo=fundo)
        if extra:
            t.texto(
                "f6.faixa",
                (bx0 + bx1) / 2,
                yb_top + 84,
                extra,
                TXT_MIN,
                OURO_CL if k == 3 else CZ_TXT,
                a="mm",
                fundo=fundo,
            )
    # painel de cima: barras
    t.texto("f6.painel", px0, p1_t - 22, T["f6_painel1"], TXT_MIN, TXT, neg=True)
    vmax = 3.5
    ys1 = lambda v: p1_b - (p1_b - p1_t) * v / vmax
    for tick in (0, 1, 2, 3):
        t.line([(px0, ys1(tick)), (px1, ys1(tick))], SEPARA, 1)
        t.texto("f6.eixo", px0 - 12, ys1(tick), str(tick), TXT_MIN, CZ_TXT, a="rm")
    for a in anos:
        v = D["cus"][a]
        ext = a in (2014, 2020)
        parcial = a in (2013, 2026)
        bw = 70
        x0, x1, yt = cx[a] - bw / 2, cx[a] + bw / 2, ys1(v)
        cor = OURO if ext else AZUL
        if parcial:
            t.rect_tracejado(x0, yt, x1, p1_b, cor, w=3, dash=9, gap=6)
        else:
            t.rect(x0, yt, x1, p1_b, fill=cor)
        t.obstaculo(f"barra{a}", x0, yt, x1, p1_b)
        t.texto(
            "f6.valor", cx[a], yt - 20, vmed(v), TXT_MIN, OURO_CL if ext else TXT, neg=ext, a="mm"
        )
        if a == 2013:
            t.texto("f6.anot", cx[a], yt - 52, T["f6_so_cartoes"], TXT_MIN, TXT, a="mm")
        if a == 2026:
            t.texto("f6.anot", cx[a], yt - 52, T["f6_sete_meses"], TXT_MIN, TXT, a="mm")
    # painel de baixo: razão
    t.texto("f6.painel", px0, p2_t - 22, T["f6_painel2"], TXT_MIN, TXT, neg=True)
    rmax = 0.18
    ys2 = lambda v: p2_b - (p2_b - p2_t) * v / rmax
    for tick in (0, 0.05, 0.10, 0.15):
        t.line([(px0, ys2(tick)), (px1, ys2(tick))], SEPARA, 1)
        t.texto("f6.eixo", px0 - 12, ys2(tick), vmed(tick), TXT_MIN, CZ_TXT, a="rm")
    cheios = list(range(2014, 2026))
    t.line([(cx[a], ys2(D["razao"][a])) for a in cheios], AZUL, 4)
    t.tracejado((cx[2025], ys2(D["razao"][2025])), (cx[2026], ys2(D["razao"][2026])), AZUL, w=4)
    for a in anos:
        c = (cx[a], ys2(D["razao"][a]))
        ext = a in (2014, 2020)
        if a in (2013, 2026):
            rr = 8
            t.ellipse(c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr, fill=BG, outline=AZUL, w=3)
        else:
            rr = 12 if ext else 8
            t.ellipse(c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr, fill=OURO if ext else AZUL)
        t.obstaculo(f"ponto{a}", c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr)
    t.texto(
        "f6.ponto",
        cx[2014],
        ys2(D["razao"][2014]) - 34,
        vmed(D["razao"][2014], 4) + "%",
        TXT_MIN,
        OURO_CL,
        neg=True,
        a="mm",
    )
    t.texto(
        "f6.ponto",
        cx[2020],
        ys2(D["razao"][2020]) + 34,
        vmed(D["razao"][2020], 4) + "%",
        TXT_MIN,
        OURO_CL,
        neg=True,
        a="mm",
    )
    t.texto(
        "f6.anot", cx[2013], ys2(D["razao"][2013]) - 34, T["f6_so_cartoes"], TXT_MIN, TXT, a="mm"
    )
    t.texto(
        "f6.anot", cx[2026], ys2(D["razao"][2026]) - 34, T["f6_sete_meses"], TXT_MIN, TXT, a="mm"
    )
    for a in anos:  # um só eixo de anos, comum aos dois painéis
        t.texto("f6.ano", cx[a], p2_b + 30, str(a), TXT_MIN, TXT, a="mm")
    yl = p2_b + 84
    x = M
    t.rect(x, yl - 10, x + 36, yl + 10, fill=AZUL)
    x = t.texto("f6.legenda", x + 48, yl, T["f6_leg1"], TXT_MIN, TXT)[0] + 36
    t.rect(x, yl - 10, x + 36, yl + 10, fill=OURO)
    x = t.texto("f6.legenda", x + 48, yl, T["f6_leg2"], TXT_MIN, TXT)[0] + 36
    t.rect_tracejado(x, yl - 10, x + 36, yl + 10, AZUL, w=3, dash=7, gap=5)
    t.texto("f6.legenda", x + 48, yl, T["f6_leg3"], TXT_MIN, TXT)
    t.esp = RTL
    t.fechar(yl + 18, T["f6_proc"])
    return t


# ---------------------------------------------------------------------- violações (medidor)
def violacoes(telas: list[Tela]) -> list[str]:
    v: list[str] = []
    for t in telas:
        for o in t.textos:
            nome = f"fig {t.fig} [{o['vaga']}] '{o['texto'][:48]}'"
            w = o["x1"] - o["x0"]
            if w > ORCAMENTO[o["vaga"]] + 0.5:
                v.append(f"{nome}: largura {w:.0f}px > orçamento {ORCAMENTO[o['vaga']]}px")
            if o["x0"] < M - 3 or o["x1"] > W - M + 3:
                v.append(f"{nome}: fora da margem horizontal ({o['x0']:.0f}..{o['x1']:.0f})")
            if o["y0"] < 0 or o["y1"] > t.h:
                v.append(f"{nome}: cortado na vertical ({o['y0']:.0f}..{o['y1']:.0f} de {t.h})")
            minimo = 34 if o["vaga"] == "titulo" else TXT_MIN
            if o["tam"] < minimo:
                v.append(f"{nome}: fonte {o['tam']}px < {minimo}px")
            c = contraste(o["cor"], o["fundo"])
            if c < 4.5:
                v.append(f"{nome}: contraste {c:.2f}:1 < 4,5:1")
            if o["caixa"]:
                bx0, by0, bx1, by1 = o["caixa"]
                if o["x0"] < bx0 or o["x1"] > bx1 or o["y0"] < by0 or o["y1"] > by1:
                    v.append(
                        f"{nome}: fora da caixa ({o['x0']:.0f},{o['y0']:.0f},{o['x1']:.0f},{o['y1']:.0f}) vs {tuple(round(q) for q in o['caixa'])}"
                    )
        PAD = 3
        L = t.textos
        for i in range(len(L)):
            a = L[i]
            for b in L[i + 1 :]:
                if (
                    a["x0"] < b["x1"] + PAD
                    and b["x0"] < a["x1"] + PAD
                    and a["y0"] < b["y1"] + PAD
                    and b["y0"] < a["y1"] + PAD
                ):
                    v.append(f"fig {t.fig}: colisão '{a['texto'][:36]}' x '{b['texto'][:36]}'")
            for nome_o, (ox0, oy0, ox1, oy1) in t.obst:
                if (
                    a["x0"] < ox1 + 2
                    and ox0 < a["x1"] + 2
                    and a["y0"] < oy1 + 2
                    and oy0 < a["y1"] + 2
                ):
                    v.append(f"fig {t.fig}: texto '{a['texto'][:36]}' toca o obstáculo {nome_o}")
    return v


# ------------------------------------------------------------------------------------- saída
FIGS = [fig1, fig2, fig3, fig4, fig5, fig6]


def construir(negativo: bool = False) -> list[Tela]:
    D = carregar()
    return [f(D, negativo) for f in FIGS]


def escrever(telas: list[Tela]) -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    info, ims = {}, []
    for t in telas:
        im = t.final()
        im.save(SAIDA / f"fig-{t.fig}.png", optimize=True)
        info[f"fig-{t.fig}.png"] = {"largura": im.width, "altura": im.height}
        ims.append(im)
    (SAIDA / "figuras.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    esc, gap = 0.4, 12
    pw = round(W * esc)
    alt = sum(round(im.height * esc) for im in ims) + gap * (len(ims) + 1)
    prev = Image.new("RGB", (pw + 2 * gap, alt), BG)
    y = gap
    for im in ims:
        r = im.resize((pw, round(im.height * esc)), Image.LANCZOS)
        prev.paste(r, (gap, y))
        y += r.height + gap
    prev.save(SAIDA / "preview.png", optimize=True)


def main() -> int:
    lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "pt-br"
    configurar(lang)
    telas = construir()
    escrever(telas)
    for t in telas:
        print(f"fig-{t.fig}.png  {W}x{t.h}")
    v = violacoes(telas)
    for x in v:
        print("VIOLAÇÃO:", x)
    print(f"{len(v)} violações")
    return 1 if v else 0


if __name__ == "__main__":
    sys.exit(main())
