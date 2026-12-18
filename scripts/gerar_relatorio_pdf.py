from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas as pdfcanvas

ROOT = Path(__file__).resolve().parent.parent
ANALISE = ROOT / "analise"
FIG = ANALISE / "figuras"
OUT = ROOT / "relatorio" / "RELATORIO_FINAL.pdf"

NAVY = colors.HexColor("#0F2740")
TEAL = colors.HexColor("#0E7C7B")
BLUE = colors.HexColor("#3B82A0")
ORANGE = colors.HexColor("#E67E22")
RED = colors.HexColor("#C0392B")
GREEN = colors.HexColor("#2E8B57")
LIGHT = colors.HexColor("#F1F5F9")
LIGHT2 = colors.HexColor("#E2E8F0")
GRID = colors.HexColor("#D5DEE8")
MUTED = colors.HexColor("#475569")
WHITE = colors.white

PAGE_W, PAGE_H = A4
MARGIN_L = 46
MARGIN_R = 46
MARGIN_T = 58
MARGIN_B = 48
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R


def load_all():
    inv = list(csv.DictReader((ANALISE / "inventario-testes.csv").open(encoding="utf-8")))
    classes = list(csv.DictReader((ANALISE / "metricas-classes.csv").open(encoding="utf-8")))
    methods = list(csv.DictReader((ANALISE / "metricas-metodos.csv").open(encoding="utf-8")))
    cov = json.loads((ANALISE / "coverage.json").read_text(encoding="utf-8"))
    cov_classes = list(csv.DictReader((ANALISE / "cobertura-classes.csv").open(encoding="utf-8")))
    mut_before = json.loads((ANALISE / "mutacao-antes-cicd.json").read_text(encoding="utf-8"))
    mut_after = json.loads((ANALISE / "mutacao-depois-cicd.json").read_text(encoding="utf-8"))
    return inv, classes, methods, cov, cov_classes, mut_before, mut_after


SS = getSampleStyleSheet()
STYLES = {
    "body": ParagraphStyle(
        "Body", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.3, leading=12.8,
        alignment=TA_JUSTIFY, textColor=colors.HexColor("#1E293B"), spaceAfter=4,
    ),
    "body_left": ParagraphStyle(
        "BodyLeft", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.3, leading=12.8,
        alignment=TA_LEFT, textColor=colors.HexColor("#1E293B"), spaceAfter=3,
    ),
    "small": ParagraphStyle(
        "Small", parent=SS["BodyText"], fontName="Helvetica", fontSize=8, leading=10.5,
        alignment=TA_LEFT, textColor=MUTED, spaceAfter=2,
    ),
    "h1": ParagraphStyle(
        "H1", parent=SS["Heading1"], fontName="Helvetica-Bold", fontSize=14.8, leading=18,
        textColor=NAVY, spaceBefore=13, spaceAfter=5, alignment=TA_LEFT,
    ),
    "h2": ParagraphStyle(
        "H2", parent=SS["Heading2"], fontName="Helvetica-Bold", fontSize=11.2, leading=14,
        textColor=TEAL, spaceBefore=8, spaceAfter=3, alignment=TA_LEFT,
    ),
    "h3": ParagraphStyle(
        "H3", parent=SS["Heading3"], fontName="Helvetica-Bold", fontSize=9.6, leading=12,
        textColor=NAVY, spaceBefore=5, spaceAfter=2, alignment=TA_LEFT,
    ),
    "bullet": ParagraphStyle(
        "Bullet", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.1, leading=12.2,
        textColor=colors.HexColor("#1E293B"), leftIndent=13, bulletIndent=2, spaceAfter=2.5,
        alignment=TA_LEFT,
    ),
    "caption": ParagraphStyle(
        "Caption", parent=SS["BodyText"], fontName="Helvetica-Oblique", fontSize=7.8, leading=9.8,
        alignment=TA_CENTER, textColor=MUTED, spaceBefore=2, spaceAfter=5,
    ),
    "cell": ParagraphStyle(
        "Cell", fontName="Helvetica", fontSize=7.4, leading=9.2, textColor=colors.HexColor("#1E293B"),
        alignment=TA_LEFT,
    ),
    "cell_c": ParagraphStyle(
        "CellC", fontName="Helvetica", fontSize=7.4, leading=9.2, textColor=colors.HexColor("#1E293B"),
        alignment=TA_CENTER,
    ),
    "th": ParagraphStyle(
        "TH", fontName="Helvetica-Bold", fontSize=7.5, leading=9.4, textColor=WHITE, alignment=TA_LEFT,
    ),
    "th_c": ParagraphStyle(
        "THC", fontName="Helvetica-Bold", fontSize=7.5, leading=9.4, textColor=WHITE, alignment=TA_CENTER,
    ),
    "callout": ParagraphStyle(
        "Callout", fontName="Helvetica", fontSize=9, leading=12.4, textColor=NAVY, alignment=TA_LEFT,
    ),
    "cover_title": ParagraphStyle(
        "CoverTitle", fontName="Helvetica-Bold", fontSize=31, leading=36, textColor=WHITE,
    ),
    "cover_sub": ParagraphStyle(
        "CoverSub", fontName="Helvetica", fontSize=15, leading=21, textColor=colors.HexColor("#D7E3EE"),
    ),
    "cover_meta": ParagraphStyle(
        "CoverMeta", fontName="Helvetica", fontSize=9.8, leading=15, textColor=colors.HexColor("#CBD5E1"),
    ),
    "toc0": ParagraphStyle(
        "TOC0", fontName="Helvetica-Bold", fontSize=9.5, leading=15, textColor=NAVY, spaceBefore=2,
    ),
    "toc1": ParagraphStyle(
        "TOC1", fontName="Helvetica", fontSize=8.6, leading=12, textColor=MUTED, leftIndent=14,
    ),
    "toc_heading": ParagraphStyle(
        "TOCHeading", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=NAVY, spaceAfter=12,
    ),
}


def P(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, STYLES[style])


def H1(text: str) -> Paragraph:
    return Paragraph(text, STYLES["h1"])


def H2(text: str) -> Paragraph:
    return Paragraph(text, STYLES["h2"])


def H3(text: str) -> Paragraph:
    return Paragraph(text, STYLES["h3"])


def bullets(items: list[str]) -> list[Paragraph]:
    return [Paragraph(t, STYLES["bullet"], bulletText="•") for t in items]


def callout(title: str, text: str, accent=TEAL, background=colors.HexColor("#F0FDFA")) -> Table:
    para = Paragraph(f"<b>{title}</b> {text}", STYLES["callout"])
    tbl = Table([[para]], colWidths=[CONTENT_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), background),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return tbl


def figure(path: Path, width: float = CONTENT_W * 0.9, caption: str | None = None) -> list:
    from PIL import Image as PILImage

    with PILImage.open(path) as img:
        w, h = img.size
    height = width * h / w
    max_h = PAGE_H - MARGIN_T - MARGIN_B - 120
    if height > max_h:
        height = max_h
        width = height * w / h
    out = [Image(str(path), width=width, height=height)]
    if caption:
        out.append(P(caption, "caption"))
    else:
        out.append(Spacer(1, 6))
    return out


def make_table(headers: list[str], rows: list[list[str]], col_widths: list[float],
               center_cols: set[int] | None = None, font: str = "cell",
               header_font: str = "th", repeat_rows: int = 1) -> Table:
    center_cols = center_cols or set()
    data = []
    header_cells = []
    for i, h in enumerate(headers):
        header_cells.append(Paragraph(str(h), STYLES["th_c" if i in center_cols else "th"]))
    data.append(header_cells)
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            style = "cell_c" if i in center_cols else font
            cells.append(Paragraph(str(val), STYLES[style]))
        data.append(cells)
    tbl = Table(data, colWidths=col_widths, repeatRows=repeat_rows)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
    ]
    for r in range(1, len(data)):
        if r % 2 == 0:
            style.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F8FAFC")))
    tbl.setStyle(TableStyle(style))
    return tbl


class RelatorioDoc(BaseDocTemplate):
    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(MARGIN_L, MARGIN_B, CONTENT_W, PAGE_H - MARGIN_T - MARGIN_B, id="normal")
        self.addPageTemplates(
            [
                PageTemplate(id="cover", frames=[frame], onPage=self.draw_cover),
                PageTemplate(id="later", frames=[frame], onPage=self.draw_later),
            ]
        )
        self._heading_count = 0

    def draw_cover(self, canv: pdfcanvas.Canvas, doc):
        canv.saveState()
        canv.setFillColor(NAVY)
        canv.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        canv.setFillColor(TEAL)
        canv.rect(0, PAGE_H - 12, PAGE_W, 12, stroke=0, fill=1)
        canv.setFillColor(ORANGE)
        canv.rect(0, PAGE_H - 16, 190, 4, stroke=0, fill=1)
        canv.setStrokeColor(colors.HexColor("#1E3A55"))
        canv.setLineWidth(1)
        for x in range(40, int(PAGE_W), 42):
            canv.line(x, 0, x, 95)
        canv.setFillColor(TEAL)
        canv.rect(MARGIN_L, PAGE_H - 170, 70, 5, stroke=0, fill=1)
        canv.setFillColor(WHITE)
        canv.setFont("Helvetica-Bold", 11)
        canv.drawString(MARGIN_L, PAGE_H - 155, "TRABALHO PRÁTICO DE TESTES · ES3")
        canv.setFont("Helvetica-Bold", 33)
        canv.drawString(MARGIN_L, PAGE_H - 225, "Raio-X do Projeto")
        canv.drawString(MARGIN_L, PAGE_H - 266, "Marshmallow")
        canv.setFont("Helvetica", 15)
        canv.setFillColor(colors.HexColor("#D7E3EE"))
        canv.drawString(MARGIN_L, PAGE_H - 305, "Relatório final de análise de testes — Etapas 1 a 7")
        canv.setFont("Helvetica", 11)
        canv.setFillColor(colors.HexColor("#9FB3C8"))
        canv.drawString(MARGIN_L, PAGE_H - 330, "Build e execução · Pirâmide · Cobertura · Métricas · Leitura qualitativa · Testabilidade · Contribuição")
        box_y = 155
        canv.setFillColor(colors.HexColor("#163451"))
        canv.roundRect(MARGIN_L, box_y, 430, 120, 6, stroke=0, fill=1)
        canv.setFillColor(colors.HexColor("#E2E8F0"))
        canv.setFont("Helvetica-Bold", 9.5)
        canv.drawString(MARGIN_L + 18, box_y + 94, "PROJETO")
        canv.drawString(MARGIN_L + 18, box_y + 62, "VERSÃO FIXADA")
        canv.drawString(MARGIN_L + 18, box_y + 30, "AMBIENTE BASE")
        canv.setFont("Helvetica", 9.5)
        canv.setFillColor(WHITE)
        canv.drawString(MARGIN_L + 126, box_y + 94, "marshmallow 4.4.0 — biblioteca Python de serialização")
        canv.drawString(MARGIN_L + 126, box_y + 62, "commit 6467453a50008eb489713c61875ba6645646b305")
        canv.drawString(MARGIN_L + 126, box_y + 30, "Python 3.12.3 · pytest 9.2.0 · 1.195 testes · 11,44 s")
        canv.setFillColor(colors.HexColor("#9FB3C8"))
        canv.setFont("Helvetica", 8.5)
        canv.drawString(MARGIN_L, 70, "Relatório gerado a partir dos artefatos em analise/ e relatorio/ · Dezembro de 2026")
        canv.restoreState()

    def draw_later(self, canv: pdfcanvas.Canvas, doc):
        canv.saveState()
        canv.setFillColor(NAVY)
        canv.setFont("Helvetica-Bold", 7.8)
        canv.drawString(MARGIN_L, PAGE_H - 32, "RAIO-X DO PROJETO MARSHMALLOW")
        canv.setFillColor(MUTED)
        canv.setFont("Helvetica", 7.5)
        canv.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 32, "Relatório final · ES3 · Etapas 1 a 7")
        canv.setStrokeColor(GRID)
        canv.setLineWidth(0.5)
        canv.line(MARGIN_L, PAGE_H - 39, PAGE_W - MARGIN_R, PAGE_H - 39)
        canv.line(MARGIN_L, 34, PAGE_W - MARGIN_R, 34)
        canv.setFillColor(MUTED)
        canv.setFont("Helvetica", 7.5)
        canv.drawString(MARGIN_L, 23, "marshmallow 4.4.0 · commit 6467453a")
        canv.drawRightString(PAGE_W - MARGIN_R, 23, f"Página {doc.page}")
        canv.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            name = flowable.style.name
            if name == "H1":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (0, text, self.page))
            elif name == "H2":
                text = flowable.getPlainText()
                self.notify("TOCEntry", (1, text, self.page))


def build() -> None:
    inv, classes, methods, cov, cov_classes, mut_before, mut_after = load_all()

    by_file = defaultdict(lambda: Counter())
    for r in inv:
        by_file[r["arquivo"]]["metodos"] += 1
        by_file[r["arquivo"]]["casos"] += int(r["casos"])
        by_file[r["arquivo"]][r["nivel"]] += 1
        by_file[r["arquivo"]][r["nivel"] + "_casos"] += int(r["casos"])
    level_methods = Counter(r["nivel"] for r in inv)
    level_cases = Counter()
    for r in inv:
        level_cases[r["nivel"]] += int(r["casos"])
    t = cov["totals"]

    story: list = []

    story.append(NextPageTemplate("later"))
    story.append(PageBreak())

    story.append(Paragraph("Sumário", STYLES["toc_heading"]))
    toc = TableOfContents()
    toc.levelStyles = [STYLES["toc0"], STYLES["toc1"]]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    story.append(H1("Resumo executivo"))
    story.append(
        P(
            "Este relatório consolida a análise de testes da biblioteca Python <b>marshmallow</b> "
            "(serialização e desserialização de tipos complexos) na versão fixada <b>4.4.0</b>, "
            "commit <font face='Courier'>6467453a50008eb489713c61875ba6645646b305</font>. O trabalho "
            "percorre sete etapas — execução da suíte, classificação na pirâmide de testes, cobertura "
            "de comandos e branches, métricas estruturais de projeto, leitura qualitativa de uma "
            "amostra de testes, análise de testabilidade e contribuição com novos testes — além de "
            "dois bônus: teste de mutação e contribuição externa em forma de patch."
        )
    )
    resumo_rows = [
        ["Etapa 1 — Build e suíte", "1.195 passed, 0 falhas, 0 erros, 0 pulados; 11,44 s", "Suíte estável e rápida em Python 3.12.3 / pytest 9.2.0; versão fixada sem alterações pendentes."],
        ["Etapa 2 — Pirâmide", "371 métodos de unidade, 282 de integração, 0 de sistema; 829 / 366 / 0 casos", "69,4 % dos casos na base (70/20/10 de referência); integração concentrada em Schema; sistema vazio pela natureza de biblioteca."],
        ["Etapa 3 — Cobertura", "C0 98,18 % (1.778/1.811); C1 97,13 % (542/558); combinada 97,93 %", "Lacunas concentradas em orderedset.py (17 linhas, 8 branches), fields.py (11 linhas) e schema.py (4 linhas)."],
        ["Etapa 4 — Métricas", "63 classes, 230 métodos; CC média 3,16 e máxima 24; LCOM médio 5,16; CBO médio 2,32 e máximo 15", "Schema é o hotspot (CBO 15, LCOM 204, WMC 151, CC 24); OrderedSet tem CBO 1 e é isolável."],
        ["Etapa 5 — Leitura de testes", "20 métodos (todos os 12 arquivos; 14 unidade / 6 integração); 2 stubs, nenhum mock", "FIRST atendido na maioria; ressalvas de isolamento pelo registro global, oráculo fraco e testes multicaso."],
        ["Etapa 6 — Testabilidade", "class_registry.py: dicionário global _registry + acoplamento via metaclass", "Proposta: classe ClassRegistry instanciável, mantendo API de módulo; teste isolado sem limpar estado global."],
        ["Etapa 7 — Novos testes", "12 testes para OrderedSet; 10 passam, 2 xfail; cobertura isolada 65,28 % → 91,67 %", "Dois defeitos de __eq__ documentados; suíte final com 1.205 passed + 2 xfailed."],
        ["Bônus — Mutação", "mutmut em orderedset.py: 59 mutantes; antes 30 mortos / 7 sobreviventes / 22 sem testes; depois 59/59 mortos", "Cobertura não garante oráculo: mutantes sobreviventes revelaram asserções fracas em discard e pop."],
    ]
    story.append(make_table(
        ["Etapa", "Resultado principal", "Leitura"],
        resumo_rows,
        [88, 190, 225],
        font="cell",
    ))
    story.append(Spacer(1, 8))
    story.append(callout(
        "Conclusão central:",
        "a suíte do marshmallow é madura, rápida e de alta cobertura, com pirâmide equilibrada. "
        "Os principais riscos não estão na falta de testes em geral, mas em pontos específicos: "
        "acoplamento e complexidade de <b>Schema</b>, dependência de estado global em "
        "<b>class_registry</b>, oráculos fracos em alguns testes e lacunas pontuais em "
        "<b>orderedset.py</b> e em caminhos de erro de <b>fields.py</b>.",
    ))

    story.append(H1("1. Contexto, versão fixada e método"))
    story.append(P(
        "O marshmallow converte objetos Python complexos em tipos nativos (como dicionários) e faz o "
        "caminho inverso, com validação declarativa via <b>Schema</b> e <b>Field</b>. É uma biblioteca pura: "
        "não tem interface gráfica, banco de dados, rede ou CLI, o que orienta a classificação dos testes. "
        "A Tabela 1 registra o ambiente e a versão fixada; os números são reproduzíveis pelos scripts em "
        "<font face='Courier'>scripts/</font>."
    ))
    env_rows = [
        ["Repositório", "marshmallow-code/marshmallow"],
        ["Versão declarada", "4.4.0 (branch dev, 19 commits após a tag 4.4.0)"],
        ["Commit fixado", "6467453a50008eb489713c61875ba6645646b305"],
        ["Código de produção", "14 arquivos Python em src/marshmallow/ · 5.043 linhas"],
        ["Testes", "12 arquivos test_*.py + base/conftest · 653 métodos test_* · 1.195 casos base · 20.126 linhas"],
        ["Ambiente base (Etapas 1–3)", "Python 3.12.3 · pytest 9.2.0 · pytest-cov 7.1.0 · coverage 7.18.0 · simplejson 4.3.0"],
        ["Ambiente das Etapas 4–7", "Python 3.14.10 · pytest 9.2.0 · radon 6.0.1 · mutmut 3.10.0 (mesmo commit)"],
        ["Integridade", "ambiente.txt registra SHA-256 dos arquivos analisados; clone sem alterações pendentes na versão fixada"],
    ]
    story.append(make_table(["Item", "Valor"], env_rows, [125, 378]))
    story.append(Spacer(1, 4))
    story.append(P(
        "As Etapas 1–3 foram medidas em Python 3.12.3; as Etapas 4–7 foram executadas sobre o mesmo commit "
        "em Python 3.14.10, por indisponibilidade do ambiente original neste host. A suíte foi reexecutada "
        "e produziu os mesmos 1.195 testes aprovados na versão base; a diferença de interpretador não altera "
        "o código analisado."
    ))

    story.append(H1("2. Etapa 1 — Build e execução da suíte"))
    story.append(H2("2.1 O que foi feito"))
    story.append(P(
        "O projeto foi instalado em modo editável em um ambiente virtual com as dependências de teste e "
        "análise. A suíte completa em <font face='Courier'>tests/</font> foi executada com "
        "<font face='Courier'>pytest</font>, cobertura C0/C1 e relatório JUnit, gravando a saída e os dados "
        "em <font face='Courier'>analise/</font> sem alterar o clone do marshmallow."
    ))
    story.append(H2("2.2 Resultados da execução"))
    suite_rows = [
        ["Testes executados", "1.195 (0 falhas, 0 erros, 0 pulados)"],
        ["Tempo total", "11,44 s (JUnit: 11,461 s)"],
        ["Métodos test_* escritos", "653 (648 coletados + 5 em MySchema fora do padrão Test*)"],
        ["Interpretador / pytest", "Python 3.12.3 / pytest 9.2.0"],
        ["Data da execução registrada", "2026-12-15 23:10 (UTC-3), host analu"],
        ["Hash dos arquivos", "31 arquivos (14 de produção + 17 de teste) com SHA-256 em analise/ambiente.txt"],
    ]
    story.append(make_table(["Indicador", "Resultado"], suite_rows, [165, 338]))
    story.append(Spacer(1, 4))
    story.append(P(
        "A execução foi totalmente verde. A Figura 1 mostra a distribuição de casos por arquivo: "
        "<font face='Courier'>test_deserialization.py</font> (399 casos), <font face='Courier'>test_validate.py</font> "
        "(221) e <font face='Courier'>test_schema.py</font> (203) concentram a maior parte da suíte. O tempo baixo "
        "decorre de a biblioteca ser totalmente em memória e sem dependências externas de I/O. A diferença "
        "entre métodos e casos vem das parametrizações, especialmente em <font face='Courier'>test_validate.py</font> "
        "(65 métodos → 221 casos) e <font face='Courier'>test_deserialization.py</font> (164 → 399)."
    ))
    story.extend(figure(FIG / "fig_suite_casos.png", CONTENT_W * 0.74, "Figura 1 — Casos coletados pelo pytest por arquivo de teste."))

    story.append(H1("3. Etapa 2 — Pirâmide de testes"))
    story.append(H2("3.1 Definições adotadas"))
    story.append(P(
        "Antes de classificar os testes, são definidos os três níveis usados neste trabalho. Como o "
        "marshmallow é uma biblioteca pura, a pirâmide é aplicada ao que a biblioteca expõe:"
    ))
    story.extend(bullets([
        "<b>Teste de unidade:</b> exercita um único componente de forma isolada — um campo de <font face='Courier'>fields</font>, "
        "um validador de <font face='Courier'>validate</font>, uma função de <font face='Courier'>utils</font>, o "
        "<font face='Courier'>ErrorStore</font>, o registro de classes ou as exceções. Pode usar um <font face='Courier'>Schema</font> "
        "mínimo apenas como apoio para acoplar o campo.",
        "<b>Teste de integração:</b> exercita a cooperação entre componentes — <font face='Courier'>Schema</font> "
        "orquestrando <font face='Courier'>fields</font> + <font face='Courier'>validate</font> + hooks "
        "(<font face='Courier'>pre_load</font>, <font face='Courier'>post_load</font>, <font face='Courier'>validates</font>, "
        "<font face='Courier'>validates_schema</font>) + <font face='Courier'>Context</font>, incluindo fluxos completos de "
        "<font face='Courier'>dump</font>/<font face='Courier'>load</font> e schemas aninhados.",
        "<b>Teste de sistema:</b> fluxo ponta a ponta através de uma fronteira externa real (HTTP, banco, CLI, arquivo). "
        "O marshmallow não tem essa fronteira; <font face='Courier'>dumps</font>/<font face='Courier'>loads</font> de JSON rodam "
        "em processo e foram classificados como integração.",
    ]))
    story.append(P(
        "A classificação foi feita por escopo predominante do arquivo/classe de teste, pois a suíte não usa "
        "marcadores de nível. Cada uma das 653 linhas do inventário tem nível e justificativa em "
        "<font face='Courier'>analise/inventario-testes.csv</font>. Há duas unidades de contagem: métodos <font face='Courier'>test_*</font> "
        "escritos e casos coletados pelo pytest (cada combinação de parâmetros vira um caso)."
    ))
    story.append(H2("3.2 Resultados"))
    story.append(make_table(
        ["Nível", "Métodos", "% métodos", "Casos", "% casos"],
        [
            ["Unidade", "371", "56,8 %", "829", "69,4 %"],
            ["Integração", "282", "43,2 %", "366", "30,6 %"],
            ["Sistema", "0", "0,0 %", "0", "0,0 %"],
            ["<b>Total</b>", "<b>653</b>", "<b>100 %</b>", "<b>1.195</b>", "<b>100 %</b>"],
        ],
        [140, 90, 90, 90, 93],
        center_cols={1, 2, 3, 4},
    ))
    story.extend(figure(FIG / "fig_piramide.png", CONTENT_W * 0.64, "Figura 2 — Pirâmide de testes do marshmallow (métodos e casos por nível)."))
    story.append(P(
        "Por casos, a distribuição é <b>69,4 % unidade / 30,6 % integração / 0 % sistema</b>, próxima da "
        "recomendação clássica 70/20/10, com o topo concentrado em integração porque o sistema é uma biblioteca "
        "in-process. Por métodos, fica 56,8 % / 43,2 % / 0 %: os testes de <font face='Courier'>Schema</font> são pouco "
        "parametrizados, enquanto testes unitários de validação são fortemente parametrizados."
    ))
    story.append(H2("3.3 Decisões de fronteira e achados"))
    story.extend(bullets([
        "<b>test_fields.py e test_options.py como unidade:</b> instanciam um <font face='Courier'>Schema</font> mínimo "
        "apenas para acoplar o campo; o objeto testado continua sendo o campo ou a opção de configuração.",
        "<b>dumps/loads como integração:</b> o fluxo JSON ponta a ponta em processo não tem fronteira externa real.",
        "<b>Métodos não coletados:</b> 5 métodos <font face='Courier'>test_*</font> estão em <font face='Courier'>class MySchema</font> "
        "(<font face='Courier'>tests/test_schema.py:1660-1739</font>), subclasse de Schema fora do padrão <font face='Courier'>Test*</font>; "
        "aparecem no inventário com 0 casos. Movê-los para uma classe <font face='Courier'>Test*</font> incorporaria 5 casos de integração.",
        "<b>Pirâmide saudável:</b> base larga (69,4 % dos casos) e integração cobrindo o acoplamento real (Schema, fields, validadores, "
        "hooks e Context) são coerentes; sistema = 0 é esperado numa biblioteca.",
    ]))

    story.append(H1("4. Etapa 3 — Cobertura de testes (C0/C1)"))
    story.append(H2("4.1 Definições e método"))
    story.append(P(
        "A cobertura foi medida com o <font face='Courier'>coverage.py</font> via <font face='Courier'>pytest-cov</font>, "
        "com a opção <font face='Courier'>--cov-branch</font>. As métricas usadas são:"
    ))
    story.extend(bullets([
        "<b>C0 (cobertura de comandos/statements):</b> percentual de comandos executados: "
        "<font face='Courier'>cobertos / statements</font>.",
        "<b>C1 (cobertura de branches):</b> percentual de arcos de decisão exercitados: "
        "<font face='Courier'>branches_cobertos / branches</font>, considerando os dois sentidos de cada decisão.",
        "<b>Cobertura combinada:</b> <font face='Courier'>(linhas_cobertas + branches_cobertos) / (statements + branches)</font>, "
        "o <font face='Courier'>percent_covered</font> do coverage.py.",
        "<b>Exclusões:</b> 89 linhas foram excluídas do denominador pelo coverage.py — blocos "
        "<font face='Courier'>if typing.TYPE_CHECKING:</font>, assinaturas <font face='Courier'>@typing.overload</font> e "
        "métodos abstratos/protocolos com corpo <font face='Courier'>...</font>. Não são código executável em tempo de execução.",
    ]))
    story.append(H2("4.2 Resultado geral"))
    story.append(make_table(
        ["Métrica", "Coberto", "Total", "Percentual"],
        [
            ["C0 — statements", "1.778", "1.811", "<b>98,18 %</b>"],
            ["C1 — branches", "542", "558", "<b>97,13 %</b>"],
            ["Combinada", "2.320", "2.369", "<b>97,93 %</b>"],
            ["Linhas não cobertas", "33", "—", "—"],
            ["Branches não cobertos", "16", "—", "—"],
            ["Branches parciais", "12", "—", "—"],
            ["Linhas excluídas", "89", "—", "—"],
        ],
        [180, 100, 100, 123],
        center_cols={1, 2, 3},
    ))
    story.append(Spacer(1, 5))
    story.extend(figure(FIG / "fig_cobertura_donut.png", CONTENT_W * 0.38, "Figura 3 — Cobertura combinada do projeto: 2.320 de 2.369 itens (97,93 %)."))
    story.append(P(
        "Dez dos 14 arquivos têm C0 = 100 % (nove com statements; <font face='Courier'>experimental/__init__.py</font> "
        "não tem statements) e nove arquivos têm C0 e C1 = 100 %. Das 63 linhas do CSV classe/módulo, "
        "<b>51 têm C0 e C1 = 100 %</b>; toda a lacuna está concentrada em cinco arquivos: "
        "<font face='Courier'>fields.py</font>, <font face='Courier'>orderedset.py</font>, "
        "<font face='Courier'>schema.py</font>, <font face='Courier'>decorators.py</font> e "
        "<font face='Courier'>validate.py</font>. Não há <font face='Courier'># pragma: no cover</font> no código-fonte: "
        "o percentual não é maquiado por supressões."
    ))
    story.append(H2("4.3 Cobertura por arquivo"))
    cov_rows = []
    for f, info in sorted(cov["files"].items()):
        s = info["summary"]
        cov_rows.append([
            f.replace("src/marshmallow/", ""),
            f"{s['num_statements']}",
            f"{s['percent_statements_covered']:.2f} %",
            f"{s['num_branches']}",
            f"{s['percent_branches_covered']:.2f} %",
            f"{s['percent_covered']:.2f} %",
            str(len(info.get("missing_lines", []))),
            str(len(info.get("missing_branches", []))),
        ])
    story.append(make_table(
        ["Arquivo", "Stmts", "C0", "Branches", "C1", "Combinada", "Linhas falt.", "Branches falt."],
        cov_rows,
        [122, 42, 58, 48, 58, 62, 52, 61],
        center_cols={1, 2, 3, 4, 5, 6, 7},
    ))
    story.append(H2("4.4 Lacunas por classe e leitura detalhada"))
    gap_rows = []
    for r in cov_classes:
        if float(r["c0_pct"]) < 100 or float(r["c1_pct"]) < 100:
            gap_rows.append([
                f"{r['arquivo'].replace('src/marshmallow/', '')} : {r['classe']}",
                r["statements"], r["c0_pct"] + " %", r["branches"], r["c1_pct"] + " %",
                r["cobertura_pct"] + " %",
                (r["linhas_descobertas"] or "—").replace(";", ", "),
                (r["branches_faltantes"] or "—").replace(";", ", "),
            ])
    story.append(make_table(
        ["Arquivo : classe", "St.", "C0", "Br.", "C1", "Comb.", "Linhas descobertas", "Branches faltantes"],
        gap_rows,
        [105, 28, 42, 28, 42, 43, 105, 110],
        center_cols={1, 2, 3, 4, 5},
    ))
    story.append(Spacer(1, 3))
    story.append(P("<b>orderedset.py (17 linhas, 8 branches, 65,28 %):</b> maior lacuna do projeto. <font face='Courier'>OrderedSet</font> "
                   "é utilitário interno usado por <font face='Courier'>Schema.set_class</font> e não tem teste dedicado. Ficam sem "
                   "exercício <font face='Courier'>__reversed__</font>, <font face='Courier'>pop</font> (incluindo conjunto vazio), "
                   "<font face='Courier'>__repr__</font> vazio, <font face='Courier'>__eq__</font> entre dois OrderedSet, "
                   "<font face='Courier'>discard</font> com chave ausente e o bloco <font face='Courier'>__main__</font>."))
    story.append(P("<b>fields.py (11 linhas, 4 branches):</b> caminhos raros de erro e validação — bytes UTF-8 inválidos em String, "
                   "<font face='Courier'>keys</font>/<font face='Courier'>values</font> inválidos em Mapping, chave ausente em "
                   "<font face='Courier'>Mapping._serialize</font>, guardas de Url/Email, <font face='Courier'>Enum(by_value=...)</font> "
                   "inválido e guarda defensiva de <font face='Courier'>Constant._validate_missing</font>."))
    story.append(P("<b>schema.py (4 linhas, 3 branches):</b> ramo <font face='Courier'>else</font> defensivo em "
                   "<font face='Courier'>SchemaMeta.resolve_hooks</font>, chaves desconhecidas em <font face='Courier'>Schema._deserialize</font>, "
                   "<font face='Courier'>ValidationError</font> de campo declarado mas não carregado em "
                   "<font face='Courier'>Schema._run_validator</font> e item de lista sem campo validado em <font face='Courier'>many=True</font>."))
    story.append(P("<b>validate.py (1 linha) e decorators.py (1 branch):</b> faltam a representação textual de <font face='Courier'>And</font> "
                   "e o ramo defensivo de <font face='Courier'>hook_config</font>. No geral, a cobertura é alta e concentrada; "
                   "a diferença entre C0 e C1 vem de 16 arcos não exercitados e 12 branches parciais, muitos deles guardas defensivas."))

    story.append(H1("5. Etapa 4 — Métricas de projeto"))
    story.append(P(
        "Python possui classes, então a unidade adotada é a <b>classe</b> definida em <font face='Courier'>src/marshmallow/*.py</font> "
        "e, para a complexidade, o <b>método/função</b> definido diretamente no corpo da classe ou no módulo. Módulos sem classes "
        "(<font face='Courier'>utils.py</font>, <font face='Courier'>decorators.py</font>, <font face='Courier'>class_registry.py</font>) "
        "têm suas funções medidas na coluna <font face='Courier'>(módulo)</font> do CSV de métodos; LCOM e CBO só se aplicam a classes. "
        "Declarações <font face='Courier'>@overload</font> (assinaturas de tipagem sem corpo executável) foram excluídas, "
        "assim como no critério de exclusão da Etapa 3."
    ))
    story.append(H2("5.1 Definições e metodologia"))
    story.extend(bullets([
        "<b>LCOM:</b> mede a falta de coesão entre métodos. Pelo LCOM1 de Chidamber &amp; Kemerer, "
        "<font face='Courier'>LCOM = max(0, P − Q)</font>, onde P é o número de pares de métodos que não compartilham "
        "atributos de instância e Q é o número de pares que compartilham ao menos um. Zero indica coesão; valores altos "
        "indicam métodos que acessam conjuntos disjuntos de estado. Como complemento, o <b>LCOM4</b> conta componentes "
        "conexos ligados por atributo compartilhado ou chamada via <font face='Courier'>self</font> (1 = uma única responsabilidade).",
        "<b>CBO:</b> número de classes distintas referenciadas por uma classe, por análise estática da AST (bases, "
        "anotações, construtores, exceções e referências qualificadas). Quanto maior, maior o acoplamento; a própria "
        "classe, builtins e símbolos de tipagem são excluídos. Chamadas dinâmicas em parâmetros não são contadas.",
        "<b>CC e WMC:</b> complexidade ciclomática de McCabe é <font face='Courier'>1 + pontos de decisão</font> do método; "
        "quanto maior, mais caminhos independentes há para testar. O radon classifica em ranks A (1–5), B (6–10), C (11–20), "
        "D (21–30), E (31–40) e F (&gt;40). O WMC é a soma das CC dos métodos da classe.",
    ]))
    story.append(P(
        "LCOM, LCOM4 e CBO foram calculados por AST próprio em <font face='Courier'>scripts/metricas_projeto.py</font>; "
        "a CC foi calculada com <font face='Courier'>radon 6.0.1</font>. Declarações <font face='Courier'>@overload</font> "
        "foram excluídas, assim como na Etapa 3. A tabela a seguir resume os resultados."
    ))
    overall_rows = [
        ["Classes analisadas", "63"],
        ["Métodos/funções analisados", "230"],
        ["CC média / máxima", "3,16 / 24"],
        ["Distribuição de rank (A/B/C/D/E/F)", "200 / 22 / 7 / 1 / 0 / 0"],
        ["Métodos com CC 1–2 / 3–5 / 6–10 / >10", "127 / 73 / 22 / 8"],
        ["Classes com LCOM = 0 / LCOM > 0", "46 / 17"],
        ["LCOM médio", "5,16"],
        ["Classes com CBO = 0 / CBO > 0", "9 / 54"],
        ["CBO médio / máximo", "2,32 / 15"],
        ["Maior WMC", "151 (Schema), seguido de 45 (Field) e 40 (Mapping)"],
    ]
    story.append(make_table(["Indicador", "Valor"], overall_rows, [195, 308]))
    story.append(Spacer(1, 4))
    story.append(P(
        "A maior parte do código é simples: <b>200 de 230 métodos (87 %)</b> têm CC ≤ 5 (rank A) e <b>46 de 63 classes</b> "
        "têm LCOM = 0. Os valores extremos se concentram em <font face='Courier'>schema.py</font> (WMC 170, CC máxima 24) "
        "e <font face='Courier'>fields.py</font> (WMC 307, CC máxima 18), os dois maiores módulos."
    ))
    story.append(H2("5.2 Complexidade ciclomática dos métodos"))
    top_cc = sorted(methods, key=lambda r: -int(r["complexidade"]))[:10]
    cc_rows = [[
        r["complexidade"], r["rank"], f"{r['classe']}.{r['metodo']}", r["arquivo"], r["linha"], r["loc"]
    ] for r in top_cc]
    story.append(make_table(
        ["CC", "Rank", "Método", "Arquivo", "Linha", "LOC"],
        cc_rows,
        [34, 36, 205, 110, 45, 42],
        center_cols={0, 1, 4, 5},
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "O único método rank D é <font face='Courier'>Schema._deserialize</font> (CC 24), que concentra tratamento de "
        "<font face='Courier'>unknown</font>, <font face='Courier'>many</font>, <font face='Courier'>partial</font>, campos "
        "aninhados e coleta de erros. Métodos com CC ≥ 10 são candidatos naturais a extração de métodos e testes de caminho."
    ))
    story.append(H2("5.3 LCOM: coesão das classes"))
    lcom_rows = []
    for r in sorted(classes, key=lambda x: -int(x["lcom"])):
        if int(r["lcom"]) > 0:
            lcom_rows.append([
                f"{r['arquivo']} : {r['classe']}", r["metodos"], r["atributos_instancia"],
                r["lcom"], r["lcom4"], r["wmc"], r["cbo"],
            ])
    story.append(make_table(
        ["Arquivo : classe", "Métodos", "Atributos self", "LCOM", "LCOM4", "WMC", "CBO"],
        lcom_rows,
        [175, 54, 66, 46, 46, 48, 44],
        center_cols={1, 2, 3, 4, 5, 6},
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "<b>Leitura:</b> <font face='Courier'>Schema</font> (LCOM 204, WMC 151) é a classe mais problemática pelas duas óticas: "
        "25 métodos, 38 atributos e ciclos de vida distintos (dump, load, validação, hooks, <font face='Courier'>_init_fields</font>, "
        "<font face='Courier'>from_dict</font>). O LCOM4 = 3 indica três agrupamentos, mas a classe acumula muitas responsabilidades. "
        "<font face='Courier'>Field</font> (LCOM 63, LCOM4 2) repete o padrão em menor escala. Já <font face='Courier'>OrderedSet</font> "
        "tem LCOM 7 / LCOM4 3, estrutura pequena e usada por <font face='Courier'>Schema.set_class</font>. Casos como "
        "<font face='Courier'>_Missing</font> (LCOM 10 / LCOM4 5) mostram a limitação da métrica: singletons sem estado são "
        "penalizados apesar de simples."
    ))
    story.append(H2("5.4 CBO: acoplamento entre classes"))
    top_cbo = sorted(classes, key=lambda r: -int(r["cbo"]))[:10]
    cbo_rows = [[f"{r['arquivo']} : {r['classe']}", r["cbo"], r["lcom"], r["wmc"]] for r in top_cbo]
    story.append(make_table(
        ["Arquivo : classe", "CBO", "LCOM", "WMC"],
        cbo_rows,
        [230, 68, 68, 68],
        center_cols={1, 2, 3},
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "<font face='Courier'>Schema</font> referencia <b>15 classes distintas</b>, incluindo Mapping, Sequence, Decimal, "
        "tipos de IP, <font face='Courier'>ErrorStore</font>, <font face='Courier'>ValidationError</font>, <font face='Courier'>Field</font>, "
        "<font face='Courier'>OrderedSet</font>, <font face='Courier'>SchemaMeta</font>, <font face='Courier'>SchemaOpts</font> e "
        "<font face='Courier'>UUID</font>. É o único CBO de dois dígitos; as demais classes ficam entre 0 e 7, com média 2,32 "
        "(9 classes têm CBO = 0)."
    ))
    story.append(H2("5.5 Síntese"))
    story.append(callout(
        "Hotspot estrutural:",
        "<b>Schema</b> concentra o maior CBO (15), o maior LCOM (204), o maior WMC (151) e a maior CC (24) — é o hotspot "
        "estrutural da biblioteca. Em segundo plano vêm <b>Field</b> (LCOM 63) e <b>Mapping</b> (CC 18, CBO 7). Em contrapartida, "
        "<b>OrderedSet</b> tem CBO = 1, é fácil de testar isoladamente e concentrava a maior lacuna de cobertura — o que motivou "
        "a Etapa 7.",
    ))

    story.append(H1("6. Etapa 5 — Leitura qualitativa dos testes"))
    story.append(H2("6.1 FIRST e dublês de teste"))
    story.append(P(
        "<b>FIRST</b> reúne cinco princípios: <b>Fast</b> (executa rápido), <b>Isolated/Independent</b> (não depende de "
        "estado deixado por outros nem da ordem), <b>Repeatable</b> (mesmo resultado sem rede, relógio ou dados externos), "
        "<b>Self-validating</b> (asserções decidem sozinhas se passou) e <b>Timely</b> (escrito no momento adequado e ligado "
        "ao comportamento que verifica). Um <b>dublê de teste</b> substitui uma dependência real: <b>dummy</b> só preenche "
        "parâmetro; <b>stub</b> fornece respostas enlatadas sem verificar interações; <b>fake</b> é uma implementação funcional "
        "simplificada; <b>mock</b> registra e verifica chamadas/argumentos. O <b>saboteur</b> é um stub que força exceções."
    ))
    story.append(P(
        "A amostra tem <b>20 métodos</b> (≈3 % dos 653), escolhida de forma estratificada intencional: 14 de unidade e 6 de "
        "integração, cobrindo os 12 arquivos de teste, formas variadas (parametrizados e não parametrizados, caminho feliz e "
        "exceção, fixtures e classes auxiliares), os dois únicos métodos com dublês e contraste de complexidade."
    ))
    story.append(H2("6.3 Quadro da amostra"))
    sample = [
        ("1", "test_fields.py:17 test_field_aliases", "Unidade", "Aliases Int/Str/Bool/URL são o mesmo objeto que Integer/String/Boolean/Url.", "1", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("2", "test_fields.py:73 TestField.test_error_raised_if_missing_is_set_on_required_field", "Unidade", "Raw(required=True, load_default=42) levanta ValueError com mensagem específica.", "1", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("3", "test_deserialization.py:51 TestDeserializingNone.test_fields_allow_none_deserialize_to_none (23 casos)", "Unidade", "Todo campo de ALL_FIELDS com allow_none=True desserializa None para None.", "1", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("4", "test_deserialization.py:86 TestFieldDeserialization.test_float_field_deserialization", "Unidade", "Float.deserialize aceita \"12.3\" e 12.3 (math.isclose).", "2", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("5", "test_deserialization.py:99 TestFieldDeserialization.test_integer_field_deserialization", "Unidade", "Integer aceita \"42\" e rejeita \"42.0\", \"bad\" e {} com \"Not a valid integer.\".", "7 (1 assert + 3 raises + 3 asserts)", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("6", "test_validate.py:39 test_url_absolute_valid (24 casos)", "Unidade", "validate.URL(relative=False) aceita URLs absolutas válidas e devolve o valor.", "1", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("7", "test_utils.py:37 test_get_value_from_object (4 casos)", "Unidade", "utils.get_value lê x e y de NamedTuple, objeto, subclasse de dict e dict.", "2", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("8", "test_utils.py:72 test_set_value", "Unidade", "set_value cria chaves simples/aninhadas e levanta ValueError ao atravessar não-dict.", "4 (3 asserts + 1 raises)", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("9", "test_error_store.py:45 TestMergeErrors.test_merging_string_and_string", "Unidade", "merge_errors(\"error1\", \"error2\") combina duas strings em lista.", "1", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("10", "test_exceptions.py:24 TestValidationError.test_str", "Unidade", "str(ValidationError(\"invalid email\")) é a mensagem, com ou sem field_name.", "2", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("11", "test_options.py:21 TestFieldOrdering.test_declared_field_order_is_maintained_on_dump", "Unidade", "dump(user) mantém a ordem declarada dos campos do UserSchema.", "1", "F✓ I✓ R✓ S✓ T✓", "Não (fixture user)"),
        ("12", "test_registry.py:7 test_serializer_has_class_registry", "Unidade", "Schema registra nome curto e caminho completo em class_registry._registry.", "4", "F✓ I⚠ R⚠ S✓ T✓", "Não"),
        ("13", "test_serialization.py:44 TestFieldSerialization.test_function_field_passed_func", "Unidade", "fields.Function serializa usando a função recebida.", "1", "F✓ I✓ R✓ S✓ T✓", "Não (fixture local)"),
        ("14", "test_schema.py:44 test_serializing_basic_object", "Integração", "UserSchema().dump(user) produz name, age (≈42.3) e registered verdadeiro.", "3", "F✓ I✓ R✓ S✓ T✓", "Não (fixture user)"),
        ("15", "test_schema.py:75 test_load_validation_error_stores_input_data_and_valid_data", "Integração", "ValidationError preserva data bruto, valid_data com campo válido e omite o inválido.", "5", "F✓ I✓ R✓ S✓ T✓", "Não (validador local)"),
        ("16", "test_schema.py:612 test_render_module", "Integração", "Schema.dumps usa o módulo definido em Meta.render_module.", "1", "F✓ I✓ R✓ S⚠ T✓", "Stub (mockjson)"),
        ("17", "test_decorators.py:133 TestPassOriginal.test_pass_original_single", "Integração", "post_load/post_dump com pass_original=True recebem o dado original e anexam campos.", "4", "F✓ I✓ R✓ S✓ T✓", "Não"),
        ("18", "test_context.py:31 TestContext.test_context_load_dump", "Integração", "Campo customizado lê Context.get() em load/dump e aplica fator do contexto.", "4", "F✓ I✓ R✓ S✓ T✓", "Não (campo customizado real)"),
        ("19", "test_deserialization.py:615 TestFieldDeserialization.test_oversized_timestamp_field_deserialization (4 casos)", "Unidade", "DateTime(timestamp/timestamp_ms) converte OverflowError/OSError em ValidationError.", "1 por caso (raises)", "F✓ I✓ R⚠ S✓ T✓", "Stub/saboteur (MockDateTime* via patch)"),
        ("20", "test_decorators.py:22 test_decorated_processors (2 casos)", "Integração", "Hooks pre/post_dump e pre/post_load recebem many/partial e preservam dado simples e many.", "4 no corpo + 7 asserts em callbacks", "F✓ I✓ R✓ S✓ T⚠", "Não"),
    ]
    sample_rows = [list(x) for x in sample]
    story.append(make_table(
        ["#", "Teste (arquivo:linha)", "Nível", "O que verifica", "Asserções", "FIRST", "Dublê"],
        sample_rows,
        [18, 105, 43, 142, 50, 60, 85],
        center_cols={0, 5},
    ))
    story.append(Spacer(1, 4))
    story.append(P("Nota: a contagem de asserções considera <font face='Courier'>assert</font> no corpo do teste e contextos "
                   "<font face='Courier'>pytest.raises</font> (cada um conta como uma verificação); asserções dentro de callbacks "
                   "foram contadas à parte.", "small"))
    story.append(H2("6.4 Leitura dos princípios FIRST"))
    story.extend(bullets([
        "<b>Fast e Self-validating:</b> todos rodam rapidamente e usam asserções ou <font face='Courier'>pytest.raises</font>. "
        "Ressalva em <b>#16 (test_render_module)</b>, com oráculo fraco: o stub devolve sempre <font face='Courier'>b\"{'foo': 42}\"</font> "
        "e a asserção só confirma a delegação ao módulo configurado, não a serialização do objeto. <b>#5</b> concentra sete verificações.",
        "<b>Isolated:</b> a maioria constrói seus próprios objetos e fixtures. <b>#12</b> verifica <font face='Courier'>class_registry._registry</font> "
        "e não limpa o estado; no mutmut, reexecutar <font face='Courier'>test_registry.py</font> no mesmo processo fez o teste falhar "
        "com <font face='Courier'>assert len(result) == 2</font>.",
        "<b>Repeatable e Timely:</b> entradas fixas, sem rede ou relógio externo. <b>#19</b> usa <font face='Courier'>patch</font> global "
        "de <font face='Courier'>datetime</font> (determinístico no sequencial, sensível ao paralelismo) e <b>#12</b> depende do histórico "
        "de classes. <b>#20</b> é pouco granular: um método parametrizado testa seis hooks, <font face='Courier'>pass_collection</font>, "
        "<font face='Courier'>many</font> e <font face='Courier'>partial</font>, com asserções em callbacks.",
    ]))
    story.append(H2("6.5 Dublês encontrados e dependências externas"))
    story.append(P(
        "A busca na suíte por Mock/MagicMock/patch/fake/stub/sentinel mostra que somente dois mecanismos de dublê são usados no projeto:"
    ))
    double_rows = [
        ["mockjson (tests/base.py:283)", "tests/test_schema.py:612 (test_render_module)", "<b>Stub</b>",
         "Substitui o módulo de renderização em Meta.render_module. dumps/loads devolvem respostas enlatadas e ignoram o argumento (dumps sempre retorna b\"{'foo': 42}\"). O teste não verifica chamadas/argumentos (não é mock) e o objeto não implementa comportamento funcional dependente da entrada (mais stub que fake)."],
        ["MockDateTimeOSError / MockDateTimeOverflowError (tests/test_deserialization.py:35-45) injetados com patch(\"datetime.datetime\", ...)", "tests/test_deserialization.py:615 (test_oversized_timestamp_field_deserialization)", "<b>Stub (saboteur)</b>",
         "Subclasses de datetime.datetime que sobrescrevem fromtimestamp para lançar OSError/OverflowError. Forçam o caminho de erro determinístico; não há expectativas nem verificação de interações (não é mock) e não implementam a operação real de forma simplificada (não é fake) — apenas sabotam o comportamento real."],
    ]
    story.append(make_table(["Dublê", "Onde", "Classificação", "Justificativa pelo uso"], double_rows, [112, 110, 65, 216]))
    story.append(Spacer(1, 3))
    story.append(P(
        "<b>Não há dummy nem mock</b> (não há MagicMock, verify ou assert_called_*). Os demais objetos não são dublês: "
        "validadores, predicados e lambdas são colaboradores reais; <font face='Courier'>ContextField</font> é uma subclasse real "
        "de <font face='Courier'>fields.Integer</font> que observa o contexto. O núcleo não tem I/O, rede ou banco; "
        "<font face='Courier'>simplejson</font> e <font face='Courier'>datetime</font> são usados de verdade, exceto no caso de "
        "simulação de erro. O <font face='Courier'>mockjson</font> serve apenas para provar o ponto de extensão."
    ))

    story.append(H1("7. Etapa 6 — Testabilidade"))
    story.append(H2("7.1 O que é testabilidade?"))
    story.append(P(
        "<b>Testabilidade</b> é a facilidade de testar um componente de forma isolada, controlável e observável. Um código é "
        "difícil de testar quando exige montar muito contexto, quando seu comportamento depende de estado global ou de ordem "
        "de execução, ou quando não é possível observar o resultado sem inspecionar detalhes privados. Os princípios de projeto "
        "envolvidos aqui são: <b>Inversão de Dependência / Dependências Explícitas</b> (módulos devem depender de abstrações "
        "injetadas, não de um estado global concreto), <b>encapsulamento de estado</b> (o estado deve pertencer a uma unidade "
        "que possa ser instanciada) e <b>isolamento de testes</b> (princípio FIRST — Independent)."
    ))
    story.append(H2("7.2 Trecho escolhido (antes)"))
    story.append(P(
        "O trecho escolhido é <font face='Courier'>src/marshmallow/class_registry.py</font>, o registro global de classes "
        "<font face='Courier'>Schema</font>, e seus pontos de uso em <font face='Courier'>SchemaMeta.__init__</font> e "
        "<font face='Courier'>Nested.schema</font>."
    ))
    story.append(H2("7.3 Diagnóstico"))
    story.extend(bullets([
        "<b>Estado global mutável compartilhado:</b> <font face='Courier'>_registry</font> é um dicionário de módulo criado uma vez "
        "no import e usado por todas as definições de Schema da aplicação e dos testes. Não é possível criar um registro limpo "
        "para um teste sem salvar/copiar/restaurar o dicionário global nem executar dois cenários independentes com o mesmo nome.",
        "<b>Acoplamento oculto via metaclass:</b> basta declarar uma classe Schema em qualquer teste para inserir duas entradas em "
        "<font face='Courier'>_registry</font> (nome curto e caminho completo), sem que o teste declare essa dependência. Os testes "
        "de <font face='Courier'>test_registry.py</font> inspecionam o estado privado e contam entradas, ficando sensíveis à ordem. "
        "No mutmut, reexecutar a suíte no mesmo processo quebrou <font face='Courier'>test_registry</font> e "
        "<font face='Courier'>test_schema</font>: uma classe já estava no registro e <font face='Courier'>get_class</font> devolveu "
        "o objeto da execução anterior.",
        "<b>Cenários de múltiplas classes por nome:</b> dependem do histórico global; testar dois casos independentes exige manipular "
        "a chave global ou usar nomes artificiais únicos.",
    ]))
    story.append(H2("7.4 Proposta de refatoração (depois)"))
    story.append(P(
        "Extrair o estado e as operações para uma classe <font face='Courier'>ClassRegistry</font>, com "
        "<font face='Courier'>_registry</font> próprio e métodos <font face='Courier'>register</font>/<font face='Courier'>get_class</font>. "
        "Um registro padrão de módulo (<font face='Courier'>_default_registry</font>) mantém as funções públicas e o acesso "
        "histórico a <font face='Courier'>_registry</font>, preservando a API atual. Opcionalmente, num segundo passo, "
        "<font face='Courier'>SchemaMeta</font> e <font face='Courier'>Nested</font> poderiam receber um "
        "<font face='Courier'>ClassRegistry</font> via opção de Meta ou injeção, isolando também o lookup de "
        "<font face='Courier'>Nested(\"Nome\")</font>."
    ))
    story.append(H3("Esboço do teste que passa a ser possível"))
    story.append(P(
        "O teste cria duas instâncias de <font face='Courier'>ClassRegistry</font>, registra um Schema em uma e verifica que a outra "
        "não o encontra (<font face='Courier'>RegistryError</font>). Também registra duas classes com o mesmo nome em módulos "
        "diferentes e confirma o erro de ambiguidade no lookup simples e a lista completa com <font face='Courier'>all=True</font>. "
        "Antes seria preciso salvar/restaurar o dicionário global e usar nomes únicos; depois, cada teste usa um registro novo, "
        "sem fixture de limpeza e seguro para paralelismo e reexecução no mesmo processo."
    ))

    story.append(H1("8. Etapa 7 — Contribuição: novos testes"))
    story.append(H2("8.1 Justificativa da escolha"))
    story.append(P(
        "O alvo foi <b>OrderedSet</b> (<font face='Courier'>src/marshmallow/orderedset.py</font>), conjunto ordenado usado como "
        "<font face='Courier'>set_class</font> padrão de Schema para preservar a ordem dos campos e em <font face='Courier'>only</font>/"
        "<font face='Courier'>exclude</font>. A escolha se justifica por três motivos:"
    ))
    story.extend(bullets([
        "<b>Maior lacuna de cobertura (Etapa 3):</b> C0 68,52 %, C1 55,56 % e combinada <b>65,28 %</b> — 17 das 33 linhas descobertas "
        "do projeto e 8 dos 16 branches, sem arquivo de teste dedicado. Faltavam <font face='Courier'>__reversed__</font>, "
        "<font face='Courier'>pop</font>, <font face='Courier'>__repr__</font> vazio, <font face='Courier'>__eq__</font> entre "
        "OrderedSet, <font face='Courier'>discard</font> com chave ausente e o bloco <font face='Courier'>__main__</font>.",
        "<b>Relevância funcional:</b> é um MutableSet da API interna usado por Schema/Nested; <font face='Courier'>pop</font> e "
        "<font face='Courier'>__reversed__</font> nunca eram chamados pela suíte.",
        "<b>Baixo acoplamento (Etapa 4):</b> CBO = 1, LCOM 7 / LCOM4 3 e WMC 20 — fácil de testar isoladamente, sem dublês.",
    ]))
    story.append(H2("8.2 Testes adicionados e cobertura"))
    new_tests = [
        ["test_init_preserves_order_and_removes_duplicates", "OrderedSet(\"abracadaba\") deduplica e preserva ordem.", "1"],
        ["test_add_appends_new_and_ignores_existing", "add de chave nova acrescenta ao fim; existente não reordena.", "1"],
        ["test_discard_removes_and_absent_is_noop", "discard remove mantendo __iter__ e __reversed__ coerentes; ausente é no-op.", "2"],
        ["test_reversed", "reversed devolve do último ao primeiro; vazio devolve iterador vazio.", "2"],
        ["test_pop_last", "pop() remove/retorna o último, atualiza len; segundo pop continua funcionando.", "5"],
        ["test_pop_first", "pop(last=False) remove e retorna o primeiro.", "2"],
        ["test_pop_empty_raises_key_error", "pop() em vazio levanta KeyError com args (\"set is empty\",).", "2"],
        ["test_repr_empty_and_non_empty", "repr vazio é OrderedSet(); não vazio é OrderedSet(['a', 'b']).", "2"],
        ["test_eq_orderedset_requires_same_order", "Dois OrderedSet só são iguais com mesma ordem e elementos.", "3"],
        ["test_eq_plain_set_is_order_insensitive", "Igualdade com set comum ignora ordem e respeita conteúdo.", "2"],
        ["test_eq_non_iterable_returns_false_instead_of_raising (xfail)", "Documenta defeito: comparar com não iterável levanta TypeError.", "1"],
        ["test_eq_list_is_not_set_equality (xfail)", "Documenta defeito: OrderedSet == lista retorna True.", "1"],
    ]
    story.append(make_table(
        ["Método de teste", "O que verifica", "Asserções"],
        new_tests,
        [175, 295, 33],
        center_cols={2},
    ))
    story.extend(figure(FIG / "fig_orderedset_cov.png", CONTENT_W * 0.56, "Figura 4 — Cobertura de orderedset.py antes e depois dos novos testes."))
    story.append(P(
        "Com os novos testes, a cobertura isolada de <font face='Courier'>orderedset.py</font> foi de <b>68,52 % → 90,74 %</b> em "
        "C0 (49/54 statements), <b>55,56 % → 94,44 %</b> em C1 (17/18 branches) e <b>65,28 % → 91,67 %</b> combinada. "
        "Restam apenas as linhas 85–89 do bloco <font face='Courier'>if __name__ == \"__main__\"</font> e o branch de entrada 84→85, "
        "que não são executados por import. A suíte completa com os novos testes terminou com <b>1.205 passed, 2 xfailed</b> "
        "(1.195 testes base + 10 novos aprovados + 2 xfail estritos)."
    ))
    story.append(H2("8.3 Defeitos revelados"))
    story.append(P(
        "Os dois testes marcados <font face='Courier'>@pytest.mark.xfail(strict=True)</font> evidenciam defeitos reais em "
        "<font face='Courier'>OrderedSet.__eq__</font> (linhas 78–81):"
    ))
    story.extend(bullets([
        "<b>Defeito 1 — TypeError ao comparar com não iterável.</b> <font face='Courier'>OrderedSet([\"a\"]) == 42</font> chama "
        "<font face='Courier'>set(42)</font> e levanta <font face='Courier'>TypeError</font>. O contrato de <font face='Courier'>__eq__</font> "
        "espera <font face='Courier'>False</font>/<font face='Courier'>NotImplemented</font> para tipos incompatíveis. Caso que evidencia: "
        "<font face='Courier'>test_eq_non_iterable_returns_false_instead_of_raising</font>.",
        "<b>Defeito 2 — igualdade com listas/strings.</b> O fallback <font face='Courier'>set(other)</font> aceita qualquer iterável, então "
        "<font face='Courier'>OrderedSet([\"a\", \"b\"]) == [\"a\", \"b\"]</font> e <font face='Courier'>OrderedSet(\"ab\") == \"ab\"</font> "
        "retornam True, embora um OrderedSet não deva se declarar igual a lista/string. O fallback deveria comparar só com "
        "<font face='Courier'>collections.abc.Set</font> ou retornar <font face='Courier'>NotImplemented</font>. Caso que evidencia: "
        "<font face='Courier'>test_eq_list_is_not_set_equality</font>.",
    ]))
    story.append(P(
        "Os <font face='Courier'>xfail</font> mantêm a suíte verde e falham com <font face='Courier'>XPASS(strict)</font> quando os "
        "defeitos forem corrigidos, forçando a atualização dos testes."
    ))

    story.append(H1("9. Bônus — Teste de mutação e contribuição externa"))
    story.append(H2("9.1 O que é teste de mutação?"))
    story.append(P(
        "O <b>teste de mutação</b> avalia a capacidade das asserções de detectar defeitos: introduz pequenas alterações "
        "(<b>mutantes</b>) no código e executa a suíte contra cada um. O mutante é <b>morto</b> quando algum teste falha, "
        "<b>sobrevivente</b> quando a suíte continua passando (oráculo fraco), fica <b>sem testes</b> quando nenhuma linha "
        "mutada é executada e pode gerar <b>timeout</b>. A taxa de mutação é a proporção de mortos sobre o total; diferente da "
        "cobertura, ela mede a qualidade das asserções, não apenas a execução."
    ))
    story.append(P(
        "Foi usado <b>mutmut 3.10.0</b> apenas em <font face='Courier'>orderedset.py</font> (59 mutantes), com "
        "<font face='Courier'>tests/test_fields.py</font> e <font face='Courier'>tests/test_options.py</font> antes e o mesmo "
        "conjunto mais <font face='Courier'>tests/test_orderedset.py</font> depois. A suíte completa não foi usada no mutmut porque "
        "o registro global de <font face='Courier'>class_registry</font> quebra a reexecução de testes de schema no mesmo processo."
    ))
    story.append(H2("9.2 Resultados"))
    story.append(make_table(
        ["Momento", "Mutantes", "Mortos", "Sobreviveram", "Timeout", "Sem testes"],
        [
            ["Antes (só testes existentes)", "59", "30", "7", "0", "22"],
            ["Depois (com test_orderedset.py) — 1ª execução", "59", "56", "2", "1", "0"],
            ["Depois (testes reforçados) — final", "<b>59</b>", "<b>59</b>", "<b>0</b>", "<b>0</b>", "<b>0</b>"],
        ],
        [178, 60, 60, 72, 60, 73],
        center_cols={1, 2, 3, 4, 5},
    ))
    story.append(Spacer(1, 3))
    story.append(P(
        "Antes, foram mortos 30/59 mutantes (50,8%), com 7 sobreviventes e 22 sem teste — exatamente nas linhas descobertas "
        "(<font face='Courier'>__reversed__</font>, <font face='Courier'>pop</font>, <font face='Courier'>__repr__</font> vazio e "
        "<font face='Courier'>__eq__</font>). Na primeira execução após os novos testes, dois sobreviveram mesmo com as linhas cobertas: "
        "<font face='Courier'>discard__mutmut_6</font> quebrava o elo reverso e não era detectado porque os testes iteravam só para frente; "
        "<font face='Courier'>pop__mutmut_4</font> alterava a mensagem de <font face='Courier'>KeyError</font>, mas o "
        "<font face='Courier'>match</font> por substring continuava casando; outro mutante causou timeout. Reforçamos as asserções com "
        "<font face='Courier'>reversed()</font> após <font face='Courier'>discard</font>, segundo <font face='Courier'>pop()</font> e "
        "comparação exata de <font face='Courier'>args</font>. A execução final matou <b>59/59 mutantes (100 %)</b>."
    ))
    story.append(callout(
        "Cobertura × mutação:",
        "a cobertura combinada subiu para 91,67 %, mas a mutação mostrou que executar linhas não basta: os mutantes sobreviventes "
        "apontaram asserções que não observavam o elo reverso nem o conteúdo exato da mensagem de erro. Cobertura é condição "
        "necessária, mas não suficiente para garantir o oráculo.",
    ))
    story.append(H2("9.3 Contribuição externa"))
    story.append(P(
        "O patch pronto está em <font face='Courier'>testes-novos/0001-adiciona-testes-orderedset.patch</font> (arquivo novo "
        "<font face='Courier'>tests/test_orderedset.py</font>, válido com <font face='Courier'>git apply --check</font>). Ele segue "
        "as convenções do projeto e pode ser enviado como PR a <font face='Courier'>marshmallow-code/marshmallow</font>. "
        "<b>O PR ainda não foi aberto</b> porque o ambiente não tem credenciais de push no repositório original; o patch fica pronto "
        "para abertura manual."
    ))

    story.append(H1("10. Conclusões e recomendações"))
    story.append(P(
        "A análise integrada das sete etapas permite uma leitura coerente da qualidade do marshmallow e dos seus testes:"
    ))
    story.extend(bullets([
        "<b>Suíte madura e rápida:</b> 1.195 testes aprovados em 11,44 s, sem falhas; pirâmide equilibrada por casos "
        "(69,4 % unidade, 30,6 % integração, 0 % sistema).",
        "<b>Cobertura alta e concentrada:</b> C0 98,18 %, C1 97,13 % e combinada 97,93 %, com 51 de 63 classes em 100 %. "
        "As lacunas estão em <font face='Courier'>orderedset.py</font>, caminhos de erro de <font face='Courier'>fields.py</font> "
        "e ramos defensivos de <font face='Courier'>schema.py</font>.",
        "<b>Hotspot estrutural em Schema:</b> CBO 15, LCOM 204, WMC 151 e CC máxima 24. Recomenda-se extrair responsabilidades de "
        "<font face='Courier'>_deserialize</font>, <font face='Courier'>_init_fields</font> e "
        "<font face='Courier'>_invoke_field_validators</font> e testar os ramos descobertos.",
        "<b>Testabilidade comprometida pelo registro global:</b> <font face='Courier'>class_registry._registry</font> vaza entre "
        "testes e quebra reexecução no mesmo processo. A proposta com <font face='Courier'>ClassRegistry</font> instanciável remove "
        "o acoplamento oculto sem quebrar a API pública.",
        "<b>Qualidade e contribuição:</b> a leitura dos 20 testes mostrou boa adesão a FIRST, mas oráculo fraco em "
        "<font face='Courier'>test_render_module</font> e testes pouco granulares. Os 12 novos testes elevaram a cobertura de "
        "<font face='Courier'>orderedset.py</font> de 65,28 % para 91,67 %, documentaram dois defeitos de <font face='Courier'>__eq__</font> "
        "e levaram a mutação de 50,8 % para 100 % (59/59 mutantes mortos).",
    ]))
    story.append(H3("Próximos passos sugeridos"))
    story.extend(bullets([
        "Implementar a refatoração de <font face='Courier'>ClassRegistry</font>, com injeção explícita em SchemaMeta/Nested, e "
        "corrigir <font face='Courier'>OrderedSet.__eq__</font> (retornar <font face='Courier'>NotImplemented</font> para não iteráveis "
        "e comparar com <font face='Courier'>collections.abc.Set</font>), atualizando os xfail.",
        "Adicionar testes para as lacunas restantes de <font face='Courier'>fields.py</font>, <font face='Courier'>schema.py</font> e "
        "para os 5 métodos não coletados em <font face='Courier'>MySchema</font>.",
        "Incorporar mutação (mutmut) e cobertura com limites mínimos em CI, começando pelos módulos de maior complexidade.",
    ]))

    story.append(H1("11. Reprodutibilidade e artefatos"))
    story.append(P(
        "Todos os números deste relatório podem ser reproduzidos a partir dos scripts e artefatos do projeto:"
    ))
    repro_rows = [
        ["Etapa 1 – ambiente", ".venv/bin/python scripts/ambiente.py", "analise/ambiente.txt"],
        ["Etapa 1 – suíte e cobertura", "pytest com --cov-branch e JUnit (comando no README)", "suite.log, resultados.xml, cobertura.xml, coverage.json"],
        ["Etapa 2 – inventário", ".venv/bin/python scripts/inventario_testes.py && .venv/bin/python scripts/classificar_testes.py", "analise/inventario-testes.csv"],
        ["Etapa 3 – cobertura por classe", ".venv/bin/python scripts/cobertura_classes.py", "analise/cobertura-classes.csv"],
        ["Etapa 4 – métricas", ".venv/bin/python scripts/metricas_projeto.py", "metricas-classes.csv, metricas-metodos.csv, metricas-resumo.txt"],
        ["Etapas 5–6 – leitura e testabilidade", "análise documentada nos relatórios específicos", "LEITURA_QUALITATIVA_TESTES.md, TESTABILIDADE.md"],
        ["Etapa 7 – novos testes", "aplicar testes-novos/test_orderedset.py e rodar pytest", "test_orderedset.py, 0001-adiciona-testes-orderedset.patch"],
        ["Bônus – mutação", "mutmut run (config em CONTRIBUICAO_NOVOS_TESTES.md)", "analise/mutacao-antes/depois.log, resultados, *-cicd.json"],
        ["Relatório e slides", "python3 scripts/gerar_figuras.py && .venv/bin/python scripts/gerar_relatorio_pdf.py && .venv/bin/python scripts/gerar_slides.py", "RELATORIO_FINAL.pdf, slides/APRESENTACAO.pptx/.pdf"],
    ]
    story.append(make_table(
        ["Finalidade", "Comando / fonte", "Artefato"],
        repro_rows,
        [108, 235, 160],
    ))
    story.append(Spacer(1, 6))
    story.append(P(
        "<b>Nota sobre o ambiente:</b> os artefatos das Etapas 1–3 foram gerados em Python 3.12.3 (pytest 9.2.0, coverage 7.18.0), "
        "conforme analise/ambiente.txt; as Etapas 4–7 foram executadas e verificadas em Python 3.14.10, reutilizando o mesmo commit "
        "e os mesmos arquivos de produção. A suíte completa na versão base foi reexecutada nesse ambiente e confirmou os 1.195 "
        "testes aprovados; com os novos testes, 1.205 passed + 2 xfailed. O PR com os novos testes não foi aberto por ausência de "
        "credenciais de push; o patch está pronto em testes-novos/."
    ))

    doc = RelatorioDoc(
        str(OUT),
        pagesize=A4,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="Raio-X do Projeto Marshmallow — Relatório Final (ES3)",
        author="Trabalho Prático de Testes — ES3",
    )
    doc.multiBuild(story)
    print("Relatório gerado em:", OUT)


if __name__ == "__main__":
    build()
