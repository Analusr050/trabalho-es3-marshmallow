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
    Preformatted,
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

# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

def load_all():
    inv = list(csv.DictReader((ANALISE / "inventario-testes.csv").open(encoding="utf-8")))
    classes = list(csv.DictReader((ANALISE / "metricas-classes.csv").open(encoding="utf-8")))
    methods = list(csv.DictReader((ANALISE / "metricas-metodos.csv").open(encoding="utf-8")))
    cov = json.loads((ANALISE / "coverage.json").read_text(encoding="utf-8"))
    cov_classes = list(csv.DictReader((ANALISE / "cobertura-classes.csv").open(encoding="utf-8")))
    mut_before = json.loads((ANALISE / "mutacao-antes-cicd.json").read_text(encoding="utf-8"))
    mut_after = json.loads((ANALISE / "mutacao-depois-cicd.json").read_text(encoding="utf-8"))
    return inv, classes, methods, cov, cov_classes, mut_before, mut_after


# ---------------------------------------------------------------------------
# Estilos
# ---------------------------------------------------------------------------

SS = getSampleStyleSheet()
STYLES = {
    "body": ParagraphStyle(
        "Body", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13.4,
        alignment=TA_JUSTIFY, textColor=colors.HexColor("#1E293B"), spaceAfter=5,
    ),
    "body_left": ParagraphStyle(
        "BodyLeft", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.5, leading=13.4,
        alignment=TA_LEFT, textColor=colors.HexColor("#1E293B"), spaceAfter=4,
    ),
    "small": ParagraphStyle(
        "Small", parent=SS["BodyText"], fontName="Helvetica", fontSize=8.2, leading=11,
        alignment=TA_LEFT, textColor=MUTED, spaceAfter=3,
    ),
    "h1": ParagraphStyle(
        "H1", parent=SS["Heading1"], fontName="Helvetica-Bold", fontSize=15.5, leading=19,
        textColor=NAVY, spaceBefore=4, spaceAfter=5, alignment=TA_LEFT,
    ),
    "h2": ParagraphStyle(
        "H2", parent=SS["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14.5,
        textColor=TEAL, spaceBefore=10, spaceAfter=4, alignment=TA_LEFT,
    ),
    "h3": ParagraphStyle(
        "H3", parent=SS["Heading3"], fontName="Helvetica-Bold", fontSize=9.8, leading=12.5,
        textColor=NAVY, spaceBefore=7, spaceAfter=2, alignment=TA_LEFT,
    ),
    "bullet": ParagraphStyle(
        "Bullet", parent=SS["BodyText"], fontName="Helvetica", fontSize=9.3, leading=12.8,
        textColor=colors.HexColor("#1E293B"), leftIndent=13, bulletIndent=2, spaceAfter=3,
        alignment=TA_LEFT,
    ),
    "code": ParagraphStyle(
        "Code", fontName="Courier", fontSize=7.2, leading=9.2, textColor=colors.HexColor("#0F172A"),
    ),
    "caption": ParagraphStyle(
        "Caption", parent=SS["BodyText"], fontName="Helvetica-Oblique", fontSize=8, leading=10,
        alignment=TA_CENTER, textColor=MUTED, spaceBefore=2, spaceAfter=7,
    ),
    "cell": ParagraphStyle(
        "Cell", fontName="Helvetica", fontSize=7.6, leading=9.6, textColor=colors.HexColor("#1E293B"),
        alignment=TA_LEFT,
    ),
    "cell_c": ParagraphStyle(
        "CellC", fontName="Helvetica", fontSize=7.6, leading=9.6, textColor=colors.HexColor("#1E293B"),
        alignment=TA_CENTER,
    ),
    "th": ParagraphStyle(
        "TH", fontName="Helvetica-Bold", fontSize=7.7, leading=9.7, textColor=WHITE, alignment=TA_LEFT,
    ),
    "th_c": ParagraphStyle(
        "THC", fontName="Helvetica-Bold", fontSize=7.7, leading=9.7, textColor=WHITE, alignment=TA_CENTER,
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


def code_block(code: str, width: float = CONTENT_W) -> Table:
    pre = Preformatted(code.strip("\n"), STYLES["code"])
    tbl = Table([[pre]], colWidths=[width])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
                ("BOX", (0, 0), (-1, -1), 0.5, GRID),
                ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return tbl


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
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
    ]
    for r in range(1, len(data)):
        if r % 2 == 0:
            style.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F8FAFC")))
    tbl.setStyle(TableStyle(style))
    return tbl


# ---------------------------------------------------------------------------
# Template com TOC, cabeçalho e rodapé
# ---------------------------------------------------------------------------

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
        # elementos gráficos discretos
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
        # caixa de metadados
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


# ---------------------------------------------------------------------------
# Construção do relatório
# ---------------------------------------------------------------------------

def build() -> None:
    inv, classes, methods, cov, cov_classes, mut_before, mut_after = load_all()

    # dados agregados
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

    # Sumário
    story.append(Paragraph("Sumário", STYLES["toc_heading"]))
    toc = TableOfContents()
    toc.levelStyles = [STYLES["toc0"], STYLES["toc1"]]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    # ------------------------------------------------------------------ Resumo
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

    # ------------------------------------------------------------- Contexto
    story.append(H1("1. Contexto, versão fixada e método"))
    story.append(P(
        "O marshmallow converte objetos Python complexos em tipos nativos (como dicionários) e faz o "
        "caminho inverso, com validação declarativa via <b>Schema</b> e campos em <b>fields</b>. É uma "
        "biblioteca pura: não possui interface gráfica, banco de dados, rede ou CLI, o que orienta toda "
        "a classificação de testes e a análise de dependências. A Tabela 1 registra o ambiente e a "
        "versão exata usada pelas medições."
    ))
    env_rows = [
        ["Repositório", "marshmallow-code/marshmallow"],
        ["Versão declarada", "4.4.0 (branch dev, 19 commits após a tag 4.4.0)"],
        ["Commit fixado", "6467453a50008eb489713c61875ba6645646b305"],
        ["Código de produção", "14 arquivos Python em src/marshmallow/ · 5.043 linhas"],
        ["Testes", "12 arquivos test_*.py + base/conftest · 653 métodos test_* · 1.195 casos base · 20.126 linhas"],
        ["Ambiente base (Etapas 1–3)", "Python 3.12.3 · pytest 9.2.0 · pytest-cov 7.1.0 · coverage 7.18.0 · simplejson 4.3.0"],
        ["Ambiente das Etapas 4–7", "Python 3.14.10 · pytest 9.2.0 · radon 6.0.1 · mutmut 3.10.0 (mesmo commit)"],
        ["Integridade", "ambiente.txt registra SHA-256 de todos os arquivos analisados; clone sem alterações pendentes na versão fixada"],
    ]
    story.append(make_table(["Item", "Valor"], env_rows, [125, 378]))
    story.append(Spacer(1, 6))
    story.append(P(
        "As Etapas 1–3 foram medidas e documentadas com o ambiente original em Python 3.12.3; os "
        "artefatos correspondentes em <font face='Courier'>analise/</font> foram preservados. As Etapas "
        "4–7 foram executadas sobre o mesmo commit em um ambiente reconstruído com Python 3.14.10, "
        "por indisponibilidade do clone e do ambiente original neste host; a suíte foi reexecutada e "
        "produziu os mesmos 1.195 testes aprovados na versão base. Essa diferença de interpretador está "
        "registrada em todos os relatórios e não altera o código analisado."
    ))
    story.append(P(
        "Os scripts em <font face='Courier'>scripts/</font> automatizam cada medição: "
        "<font face='Courier'>ambiente.py</font> (versão, pacotes e hashes), "
        "<font face='Courier'>inventario_testes.py</font> e <font face='Courier'>classificar_testes.py</font> "
        "(Etapa 2), <font face='Courier'>cobertura_classes.py</font> (Etapa 3) e "
        "<font face='Courier'>metricas_projeto.py</font> (Etapa 4). A leitura qualitativa, a proposta de "
        "refatoração e os novos testes foram documentados nos relatórios específicos e consolidados aqui."
    ))

    # ---------------------------------------------------------------- Etapa 1
    story.append(H1("2. Etapa 1 — Build e execução da suíte"))
    story.append(H2("2.1 O que foi feito"))
    story.append(P(
        "O projeto foi instalado em modo editável (<font face='Courier'>pip install -e ./marshmallow</font>) "
        "dentro de um ambiente virtual, com as dependências de teste e análise (<font face='Courier'>pytest</font>, "
        "<font face='Courier'>pytest-cov</font>, <font face='Courier'>simplejson</font>, <font face='Courier'>radon</font>). "
        "Em seguida, a suíte completa em <font face='Courier'>tests/</font> foi executada com o comando abaixo, "
        "que grava a saída completa, o relatório JUnit e os dados de cobertura em <font face='Courier'>analise/</font> "
        "sem sujar o clone:"
    ))
    story.append(code_block(
        "cd marshmallow\n"
        "COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \\\n"
        "    -p no:cacheprovider --cov=marshmallow --cov-branch \\\n"
        "    --cov-report=term-missing \\\n"
        "    --cov-report=xml:../analise/cobertura.xml \\\n"
        "    --cov-report=json:../analise/coverage.json \\\n"
        "    -o junit_family=legacy --junitxml=../analise/resultados.xml 2>&1 \\\n"
        "    | tee ../analise/suite.log"
    ))
    story.append(Spacer(1, 5))
    story.append(H2("2.2 Resultados da execução"))
    suite_rows = [
        ["Testes executados", "1.195 (0 falhas, 0 erros, 0 pulados)"],
        ["Tempo total", "11,44 s (JUnit: 11,461 s)"],
        ["Métodos test_* escritos", "653 (648 coletados + 5 em classe MySchema fora do padrão Test*)"],
        ["Interpretador / pytest", "Python 3.12.3 / pytest 9.2.0"],
        ["Data da execução registrada", "2026-12-15 23:10 (UTC-3), host analu"],
        ["Hashe dos arquivos", "31 arquivos (14 de produção + 17 de teste) com SHA-256 em analise/ambiente.txt"],
    ]
    story.append(make_table(["Indicador", "Resultado"], suite_rows, [165, 338]))
    story.append(Spacer(1, 6))
    story.append(P(
        "A execução foi totalmente verde. A distribuição de casos por arquivo (Figura 1) mostra que "
        "<font face='Courier'>tests/test_deserialization.py</font> (399 casos), <font face='Courier'>test_validate.py</font> "
        "(221) e <font face='Courier'>test_schema.py</font> (203) concentram a maior parte da suíte; os demais "
        "arquivos cobrem campos, serialização, decoradores, registro, opções, contexto, exceções, erros e utilitários. "
        "O tempo baixo decorre de a biblioteca ser totalmente em memória e sem dependências externas de I/O."
    ))
    story.extend(figure(FIG / "fig_suite_casos.png", CONTENT_W * 0.86, "Figura 1 — Casos coletados pelo pytest por arquivo de teste (base: 1.195 casos)."))
    story.append(P(
        "A Tabela 3 resume os métodos e casos por arquivo e já antecipa os números usados na Etapa 2. "
        "A diferença entre métodos e casos vem das parametrizações (<font face='Courier'>@pytest.mark.parametrize</font>), "
        "especialmente em <font face='Courier'>test_validate.py</font> (65 métodos → 221 casos) e "
        "<font face='Courier'>test_deserialization.py</font> (164 métodos → 399 casos)."
    ))
    suite_file_rows = []
    for f, c in sorted(by_file.items()):
        suite_file_rows.append([f.replace("tests/", ""), str(c["metodos"]), str(c["casos"])])
    story.append(make_table(
        ["Arquivo", "Métodos test_*", "Casos"],
        suite_file_rows + [["<b>Total</b>", "<b>653</b>", "<b>1.195</b>"]],
        [260, 122, 121],
        center_cols={1, 2},
    ))

    # ---------------------------------------------------------------- Etapa 2
    story.append(PageBreak())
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
        "marcadores de nível nem separação de diretórios. Em arquivos mistos, a separação ocorreu por classe de teste; "
        "cada uma das 653 linhas do inventário tem nível e justificativa em <font face='Courier'>analise/inventario-testes.csv</font>."
    ))
    story.append(H2("3.2 Resultados"))
    story.append(P(
        "Há duas unidades de contagem possíveis: métodos <font face='Courier'>test_*</font> escritos e casos coletados "
        "pelo pytest (cada combinação de parâmetros vira um caso). A Tabela 4 e a Figura 2 apresentam as duas visões."
    ))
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
    story.extend(figure(FIG / "fig_piramide.png", CONTENT_W * 0.8, "Figura 2 — Pirâmide de testes do marshmallow (métodos e casos por nível)."))
    story.append(P(
        f"Por casos, a distribuição é <b>69,4 % unidade / 30,6 % integração / 0 % sistema</b>, próxima da "
        "recomendação clássica 70/20/10 de Valente (2020), com o topo concentrado em integração porque o sistema "
        "é uma biblioteca in-process. Por métodos, a proporção fica 56,8 % / 43,2 % / 0 %: a integração sobe porque "
        "os testes de <font face='Courier'>Schema</font> são pouco parametrizados, enquanto muitos testes unitários de "
        "validação são fortemente parametrizados."
    ))
    file_pyr_rows = []
    for f, c in sorted(by_file.items()):
        file_pyr_rows.append([
            f.replace("tests/test_", "").replace(".py", ""),
            str(c["unidade"]), str(c["integracao"]), str(c.get("sistema", 0)),
            str(c["metodos"]), str(c["casos"]),
            str(c["unidade_casos"]), str(c["integracao_casos"]),
        ])
    story.append(H3("Distribuição por arquivo"))
    story.append(make_table(
        ["Arquivo", "U (met.)", "I (met.)", "S", "Total met.", "Casos", "U (casos)", "I (casos)"],
        file_pyr_rows + [["<b>Total</b>", "<b>371</b>", "<b>282</b>", "<b>0</b>", "<b>653</b>", "<b>1.195</b>", "<b>829</b>", "<b>366</b>"]],
        [120, 48, 48, 26, 54, 46, 55, 55],
        center_cols={1, 2, 3, 4, 5, 6, 7},
    ))
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_piramide_arquivos.png", CONTENT_W * 0.86, "Figura 3 — Métodos de unidade e integração por arquivo de teste."))
    story.append(H2("3.3 Decisões de fronteira e achados"))
    story.extend(bullets([
        "<b>test_fields.py como unidade:</b> classes como <font face='Courier'>TestNestedField</font> e "
        "<font face='Courier'>TestFieldPreAndPostLoad</font> instanciam um <font face='Courier'>Schema</font> mínimo para "
        "acoplar o campo; o objeto do teste continua sendo o campo.",
        "<b>test_options.py como unidade:</b> valida opções de configuração (ordem de campos, <font face='Courier'>include</font>, "
        "<font face='Courier'>many</font>) em schemas mínimos, sem fluxo completo de API.",
        "<b>dumps/loads como integração:</b> JSON de ponta a ponta em processo não tem fronteira externa real.",
        "<b>Métodos não coletados:</b> 5 métodos test_* estão dentro de <font face='Courier'>class MySchema</font> "
        "(<font face='Courier'>tests/test_schema.py:1660-1739</font>), subclasse de Schema que não segue o padrão "
        "<font face='Courier'>Test*</font>; por isso aparecem no inventário com 0 casos e não são executados pelo pytest. "
        "Mover para uma classe <font face='Courier'>Test*</font> incorporaria 5 casos de integração à suíte.",
        "<b>Pirâmide saudável:</b> a base larga (69,4 % dos casos) e a integração cobrindo os pontos de acoplamento reais "
        "(Schema ↔ fields, validadores, hooks e Context) são coerentes; sistema = 0 é esperado para uma biblioteca.",
    ]))

    # ---------------------------------------------------------------- Etapa 3
    story.append(PageBreak())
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
    story.extend(figure(FIG / "fig_cobertura_donut.png", CONTENT_W * 0.46, "Figura 4 — Cobertura combinada do projeto: 2.320 de 2.369 itens (97,93 %)."))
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
    story.append(Spacer(1, 5))
    story.extend(figure(FIG / "fig_cobertura_arquivos.png", CONTENT_W * 0.94, "Figura 5 — Cobertura C0 e C1 por arquivo de produção."))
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
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_cobertura_lacunas.png", CONTENT_W * 0.72, "Figura 6 — Distribuição das lacunas (linhas + branches) por arquivo."))
    story.append(P("<b>orderedset.py (17 linhas, 8 branches, 65,28 %):</b> é a maior lacuna do projeto. "
                   "<font face='Courier'>OrderedSet</font> é um utilitário interno (lista ligada + dicionário) usado por "
                   "<font face='Courier'>Schema.set_class</font>; não tem arquivo de teste dedicado. Ficam sem exercício "
                   "<font face='Courier'>__reversed__</font> (linhas 60–64), <font face='Courier'>pop</font> (67–71 e erro de "
                   "conjunto vazio), o ramo vazio de <font face='Courier'>__repr__</font> (75), <font face='Courier'>__eq__</font> "
                   "entre dois OrderedSet (79–80), <font face='Courier'>discard</font> com chave ausente (47→−46) e o bloco "
                   "<font face='Courier'>if __name__ == \"__main__\"</font> (85–89)."))
    story.append(P("<b>fields.py (11 linhas, 4 branches, 98,57 %):</b> todas as lacunas são caminhos de erro/validação de "
                   "configuração raros: bytes UTF-8 inválidos em <font face='Courier'>String._deserialize</font> (906–907); "
                   "<font face='Courier'>Mapping.__init__</font> com <font face='Courier'>keys</font>/<font face='Courier'>values</font> "
                   "inválidos (1627–1628, 1637–1638); ramo <font face='Courier'>k not in keys</font> em "
                   "<font face='Courier'>Mapping._serialize</font> (1676→1675); guardas de mensagem de erro textual em "
                   "<font face='Courier'>Url.__init__</font> e <font face='Courier'>Email.__init__</font> (1773, 1798); "
                   "<font face='Courier'>Enum.__init__</font> com <font face='Courier'>by_value</font> inválido (1962–1963); e a "
                   "guarda defensiva de <font face='Courier'>Constant._validate_missing</font> (2135)."))
    story.append(P("<b>schema.py (4 linhas, 3 branches, 98,81 %):</b> ramo <font face='Courier'>else</font> de "
                   "<font face='Courier'>SchemaMeta.resolve_hooks</font> comentado no código como inalcançável (183); "
                   "laço de chaves desconhecidas em <font face='Courier'>Schema._deserialize</font> com valor de "
                   "<font face='Courier'>unknown</font> fora das constantes suportadas (699→695); "
                   "<font face='Courier'>ValidationError</font> de campo declarado mas não carregado em "
                   "<font face='Courier'>Schema._run_validator</font> (804, 803→804); e item de lista sem campo validado em "
                   "<font face='Courier'>many=True</font> com <font face='Courier'>@validates</font> (1147–1148)."))
    story.append(P("<b>validate.py (1 linha, 99,70 %) e decorators.py (1 branch, 97,44 %):</b> falta a representação textual de "
                   "<font face='Courier'>And</font> (linha 69) e o ramo falso de <font face='Courier'>if hook_config is not None</font> "
                   "(251→254), um estado defensivo raro. No geral, a cobertura é alta e concentrada; a diferença C0–C1 vem de "
                   "16 arcos não exercitados e 12 branches parciais, muitos deles guardas defensivas."))

    # ---------------------------------------------------------------- Etapa 4
    story.append(PageBreak())
    story.append(H1("5. Etapa 4 — Métricas de projeto"))
    story.append(P(
        "Python possui classes, então a unidade adotada é a <b>classe</b> definida em <font face='Courier'>src/marshmallow/*.py</font> "
        "e, para a complexidade, o <b>método/função</b> definido diretamente no corpo da classe ou no módulo. Módulos sem classes "
        "(<font face='Courier'>utils.py</font>, <font face='Courier'>decorators.py</font>, <font face='Courier'>class_registry.py</font>) "
        "têm suas funções medidas na coluna <font face='Courier'>(módulo)</font> do CSV de métodos; LCOM e CBO só se aplicam a classes. "
        "Declarações <font face='Courier'>@overload</font> (assinaturas de tipagem sem corpo executável) foram excluídas, "
        "assim como no critério de exclusão da Etapa 3."
    ))
    story.append(H2("5.1 O que é LCOM?"))
    story.append(P(
        "<b>LCOM (Lack of Cohesion of Methods — ausência de coesão entre métodos)</b> mede o quanto os métodos de uma classe "
        "compartilham o estado dela. Quanto menor, mais coesa é a classe. Foi usado o <b>LCOM de Chidamber &amp; Kemerer "
        "(LCOM1)</b>: para os métodos da classe, <font face='Courier'>P</font> é o número de pares que <b>não</b> compartilham "
        "nenhum atributo de instância (<font face='Courier'>self.x</font>) e <font face='Courier'>Q</font> é o número de pares "
        "que compartilham ao menos um atributo; <font face='Courier'>LCOM = max(0, P − Q)</font>. Zero indica coesão; valores altos "
        "indicam métodos que acessam conjuntos disjuntos de estado."
    ))
    story.append(P(
        "Como complemento, foi calculado o <b>LCOM4</b> (Hitz &amp; Montazeri): número de componentes conexos do grafo em que "
        "dois métodos são ligados quando compartilham atributo de instância ou quando um chama o outro via "
        "<font face='Courier'>self</font>. <font face='Courier'>LCOM4 = 1</font> indica uma única responsabilidade conectada; "
        "valores maiores indicam agrupamentos separados. Limitações: todos os métodos definidos na classe entram na conta "
        "(incluindo dunder methods e propriedades), o que penaliza classes com métodos utilitários curtos e sem estado; "
        "LCOM4 atenua esse efeito."
    ))
    story.append(H2("5.2 O que é CBO?"))
    story.append(P(
        "<b>CBO (Coupling Between Object Classes — acoplamento entre classes)</b> é o número de <b>classes distintas</b> "
        "referenciadas por uma classe. Quanto maior, maior a dependência em relação a outras classes e maior o custo de "
        "testar e evoluir a classe isoladamente. O cálculo foi feito por análise estática da AST: contam bases/herança, "
        "anotações de tipo, construtores, <font face='Courier'>isinstance</font>/exceções e referências qualificadas por módulo. "
        "Excluem-se a própria classe, builtins, construções de <font face='Courier'>typing</font>/<font face='Courier'>__future__</font> "
        "e símbolos do projeto que não são classes (constantes/funções); incluem-se classes do projeto e da biblioteca padrão "
        "usadas como tipo. É uma aproximação: chamadas dinâmicas em parâmetros (<font face='Courier'>obj.metodo()</font>) não "
        "revelam o tipo do colaborador e não são contadas."
    ))
    story.append(H2("5.3 O que é complexidade ciclomática?"))
    story.append(P(
        "<b>Complexidade ciclomática (CC)</b> é a métrica de McCabe que estima o número de caminhos linearmente independentes "
        "em um método: de forma intuitiva, <font face='Courier'>CC = 1 + número de pontos de decisão</font> (ramificações "
        "<font face='Courier'>if/elif</font>, laços, <font face='Courier'>except</font>, expressões booleanas, compreensões etc.). "
        "Valores maiores exigem mais casos de teste para cobrir os caminhos e tornam o método mais difícil de entender. "
        "O <font face='Courier'>radon</font> classifica a CC em ranks: <b>A</b> (1–5), <b>B</b> (6–10), <b>C</b> (11–20), "
        "<b>D</b> (21–30), <b>E</b> (31–40) e <b>F</b> (&gt;40). O <b>WMC (Weighted Methods per Class)</b> é a soma das CC dos "
        "métodos de uma classe, resumindo o tamanho/complexidade total dela."
    ))
    story.append(H2("5.4 Metodologia e visão geral"))
    story.append(make_table(
        ["Métrica", "Definição adotada", "Implementação"],
        [
            ["LCOM (principal)", "LCOM1 de Chidamber & Kemerer: max(0, P − Q) sobre pares de métodos e atributos self.x.", "AST próprio em scripts/metricas_projeto.py"],
            ["LCOM4 (complementar)", "Componentes conexos ligando métodos por atributo compartilhado ou chamada via self.", "AST próprio"],
            ["CBO", "Classes distintas referenciadas (bases, anotações, construtores, exceções, referências qualificadas).", "AST próprio com resolução de imports"],
            ["CC por método", "Complexidade de McCabe calculada pelo radon.complexity.cc_visit; rank A–F.", "radon 6.0.1"],
            ["WMC", "Soma das CC dos métodos da classe.", "derivado do CSV"],
        ],
        [108, 268, 127],
    ))
    story.append(Spacer(1, 5))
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
    story.append(Spacer(1, 5))
    story.extend(figure(FIG / "fig_cc_rank.png", CONTENT_W * 0.56, "Figura 7 — Distribuição dos 230 métodos/funções por rank de complexidade (radon)."))
    story.append(P(
        "A maior parte do código é simples: <b>200 de 230 métodos (87 %)</b> têm CC ≤ 5 (rank A) e <b>46 de 63 classes</b> "
        "têm LCOM = 0. Os valores extremos se concentram em <font face='Courier'>schema.py</font> (3 classes, WMC 170, CC máxima 24) "
        "e <font face='Courier'>fields.py</font> (35 classes, WMC 307, CC máxima 18), os dois maiores módulos do projeto."
    ))
    story.append(H2("5.5 Complexidade ciclomática dos métodos"))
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
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_cc_top.png", CONTENT_W * 0.94, "Figura 8 — Os 10 métodos com maior complexidade ciclomática."))
    story.append(P(
        "O único método rank D é <font face='Courier'>Schema._deserialize</font> (CC 24), que concentra o tratamento de "
        "<font face='Courier'>unknown</font>, <font face='Courier'>many</font>, <font face='Courier'>partial</font>, campos "
        "aninhados e coleta de erros — e também é um dos pontos com mais branches no relatório de cobertura. Os métodos com "
        "CC ≥ 10 são os candidatos naturais a refatoração por extração de métodos e aos testes de caminho mais difíceis."
    ))
    story.append(H2("5.6 LCOM: coesão das classes"))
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
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_lcom_top.png", CONTENT_W * 0.86, "Figura 9 — Classes com maior LCOM (top 10)."))
    story.append(P(
        "<b>Leitura:</b> <font face='Courier'>Schema</font> (LCOM 204, WMC 151) é a classe mais problemática pelas duas óticas: "
        "25 métodos, 38 atributos de instância e métodos que tratam ciclos de vida distintos (<font face='Courier'>__init__</font>, "
        "<font face='Courier'>dump</font>, <font face='Courier'>load</font>, validação, hooks, <font face='Courier'>_init_fields</font>, "
        "<font face='Courier'>from_dict</font> etc.). O LCOM4 = 3 mostra três grandes agrupamentos conectados, mas a classe acumula "
        "muitas responsabilidades. <font face='Courier'>Field</font> (LCOM 63, LCOM4 2) repete o padrão em menor escala. "
        "<font face='Courier'>_Missing</font> (LCOM 10, LCOM4 5) é um artefato didático da métrica: é um singleton sem estado cujos "
        "5 métodos dunder apenas retornam <font face='Courier'>False</font>/<font face='Courier'>self</font>/repr, então não há estado "
        "para compartilhar. <font face='Courier'>Number</font> tem LCOM 17 mas LCOM4 = 1: todos os métodos estão conectados, porém "
        "usam subconjuntos diferentes de atributos. <font face='Courier'>OrderedSet</font> tem LCOM 7 / LCOM4 3, estrutura pequena e "
        "usada por <font face='Courier'>Schema.set_class</font>."
    ))
    story.append(H2("5.7 CBO: acoplamento entre classes"))
    top_cbo = sorted(classes, key=lambda r: -int(r["cbo"]))[:10]
    cbo_rows = [[f"{r['arquivo']} : {r['classe']}", r["cbo"], r["lcom"], r["wmc"]] for r in top_cbo]
    story.append(make_table(
        ["Arquivo : classe", "CBO", "LCOM", "WMC"],
        cbo_rows,
        [230, 68, 68, 68],
        center_cols={1, 2, 3},
    ))
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_cbo_top.png", CONTENT_W * 0.86, "Figura 10 — Classes com maior CBO (top 10)."))
    story.append(P(
        "<font face='Courier'>Schema</font> referencia <b>15 classes distintas</b>: "
        "<font face='Courier'>collections.abc.Mapping</font>, <font face='Courier'>collections.abc.Sequence</font>, "
        "<font face='Courier'>decimal.Decimal</font>, <font face='Courier'>ipaddress.IPv4Address</font>, "
        "<font face='Courier'>IPv4Interface</font>, <font face='Courier'>IPv6Address</font>, <font face='Courier'>IPv6Interface</font>, "
        "<font face='Courier'>error_store.ErrorStore</font>, <font face='Courier'>exceptions.StringNotCollectionError</font>, "
        "<font face='Courier'>exceptions.ValidationError</font>, <font face='Courier'>fields.Field</font>, "
        "<font face='Courier'>orderedset.OrderedSet</font>, <font face='Courier'>schema.SchemaMeta</font>, "
        "<font face='Courier'>schema.SchemaOpts</font> e <font face='Courier'>uuid.UUID</font>. É o único CBO de dois dígitos; "
        "as demais classes ficam entre 0 e 7, com média 2,32. Nove classes têm CBO = 0: <font face='Courier'>_Missing</font>, "
        "<font face='Courier'>MarshmallowHook</font>, <font face='Courier'>ErrorStore</font>, <font face='Courier'>MarshmallowError</font>, "
        "<font face='Courier'>RegistryError</font>, <font face='Courier'>_BaseFieldKwargs</font>, <font face='Courier'>SchemaOpts</font>, "
        "<font face='Courier'>SchemaValidator</font> e <font face='Courier'>RenderModule</font>."
    ))
    story.append(H2("5.8 Síntese"))
    story.append(callout(
        "Hotspot estrutural:",
        "<b>Schema</b> concentra simultaneamente o maior CBO (15), o maior LCOM (204), o maior WMC (151) e a maior CC (24) — "
        "é a \"classe-deus\" da biblioteca. Em segundo plano vêm <b>Field</b> (LCOM 63) e <b>Mapping</b> (CC 18, CBO 7). "
        "Em contrapartida, <b>OrderedSet</b> tem CBO = 1 (apenas <font face='Courier'>collections.abc.MutableSet</font>), é fácil de "
        "testar isoladamente e concentrava a maior lacuna de cobertura — o que motivou a Etapa 7. O estado global de "
        "<font face='Courier'>class_registry</font> não aparece no CBO de classe porque o módulo não tem classes; é o principal "
        "problema de testabilidade, tratado na Etapa 6.",
    ))

    # ---------------------------------------------------------------- Etapa 5
    story.append(PageBreak())
    story.append(H1("6. Etapa 5 — Leitura qualitativa dos testes"))
    story.append(H2("6.1 O que é FIRST?"))
    story.append(P(
        "<b>FIRST</b> é um conjunto de cinco princípios de boas práticas para testes automatizados:"
    ))
    story.extend(bullets([
        "<b>F — Fast (rápido):</b> o teste executa em milissegundos/segundos, para ser rodado com frequência.",
        "<b>I — Isolated/Independent (isolado/independente):</b> o teste não depende de estado deixado por outros nem de ordem de execução.",
        "<b>R — Repeatable (repetível):</b> produz o mesmo resultado em qualquer máquina/execução, sem depender de rede, relógio ou dados externos.",
        "<b>S — Self-validating (auto-verificável):</b> o teste decide sozinho se passou ou falhou, por asserções (comparações verificáveis), sem inspeção manual.",
        "<b>T — Timely (oportuno/rastreável):</b> o teste é escrito no momento adequado e está ligado ao componente/comportamento que verifica.",
    ]))
    story.append(H2("6.2 O que são dublês de teste?"))
    story.append(P(
        "Um <b>dublê de teste</b> é um objeto que substitui uma dependência real durante o teste. Segundo a taxonomia de "
        "<b>Gerard Meszaros</b>, os tipos são:"
    ))
    story.extend(bullets([
        "<b>Dummy:</b> objeto passado apenas para preencher um parâmetro; nunca é usado.",
        "<b>Stub:</b> fornece respostas enlatadas às chamadas feitas durante o teste, sem verificar interações.",
        "<b>Fake:</b> implementação funcional simplificada (por exemplo, banco em memória), que funciona de verdade para o que o teste precisa.",
        "<b>Mock:</b> objeto que registra/verifica expectativas de chamadas e argumentos (interação), não só o resultado.",
        "Além desses, a literatura costuma citar o <b>saboteur</b>: um stub que força exceções/erros em caminhos difíceis (é uma variação de stub).",
    ]))
    story.append(P(
        "A amostra tem 20 métodos (≈3 % dos 653), escolhida por amostragem estratificada intencional: cobertura de todos os "
        "12 arquivos de teste; proporcionalidade 14 de unidade e 6 de integração (70 %/30 %, próxima à suíte por casos); "
        "diversidade de forma (parametrizados e não parametrizados, caminho feliz e exceção, fixtures, classes auxiliares locais); "
        "inclusão deliberada dos dois únicos métodos com dublês; e contraste de complexidade (testes com uma ou várias asserções, "
        "um deles com asserções em callbacks)."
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
    story.extend(figure(FIG / "fig_first.png", CONTENT_W * 0.54, "Figura 11 — Aderência plena aos critérios FIRST nos 20 métodos da amostra."))
    story.extend(bullets([
        "<b>Fast:</b> atende em todos; a suíte completa roda em menos de 1 s no ambiente das Etapas 4–7 (11,44 s em Python 3.12.3 com cobertura) e os testes individuais são na casa de milissegundos.",
        "<b>Isolated:</b> atende na maioria; cada teste constrói seus próprios campos/schemas/objetos e os fixtures são recriados por teste. Ressalva em <b>#12</b>: verifica diretamente <font face='Courier'>class_registry._registry</font> e não limpa o estado que cria; na execução do mutmut, reexecutar <font face='Courier'>test_registry.py</font> no mesmo processo fez o teste falhar com <font face='Courier'>assert len(result) == 2</font>. <b>#20</b> e <b>#17</b> definem classes Schema locais que também registram resíduo global (não quebram porque não fazem lookup por nome).",
        "<b>Repeatable:</b> atende na maioria; entradas fixas, sem rede e sem relógio externo. <b>#19</b> usa <font face='Courier'>patch(\"datetime.datetime\")</font> global — determinístico sequencialmente, mas sensível a paralelismo; <b>#12</b> depende do histórico de classes registradas na sessão.",
        "<b>Self-validating:</b> todos usam assert/pytest.raises. Porém <b>#16 (test_render_module)</b> tem oráculo fraco: <font face='Courier'>mockjson.dumps</font> ignora o argumento e devolve sempre <font face='Courier'>b\"{'foo': 42}\"</font>; a asserção só confirma a delegação ao módulo configurado, não a serialização do objeto. <b>#5</b> concentra sete verificações no mesmo método.",
        "<b>Timely:</b> testes ao lado do código, nomenclatura test_*, várias referências a issues/PRs (#111, #1357, #1808, #347, #62, #2102). <b>#20</b> é o exemplo menos granular: um único método parametrizado testa seis hooks, pass_collection, many e partial, com asserções dentro de callbacks.",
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
    story.append(Spacer(1, 5))
    story.append(code_block(
        "# tests/base.py:283 — respostas enlatadas, independentes da entrada\n"
        "class mockjson:  # noqa: N801\n"
        "    @staticmethod\n"
        "    def dumps(val):\n"
        "        return b\"{'foo': 42}\"\n"
        "    @staticmethod\n"
        "    def loads(val):\n"
        "        return {\"foo\": 42}\n"
        "\n"
        "# tests/test_deserialization.py:35-45 — stubs que forçam exceção\n"
        "class MockDateTimeOverflowError(dt.datetime):\n"
        "    def fromtimestamp(self, *args, **kwargs):\n"
        "        raise OverflowError\n"
        "\n"
        "class MockDateTimeOSError(dt.datetime):\n"
        "    def fromtimestamp(self, *args, **kwargs):\n"
        "        raise OSError"
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "<b>Não há dummy nem mock</b> propriamente ditos (não há MagicMock, verify ou assert_called_*). "
        "Os demais objetos usados nos testes não são dublês na acepção de Meszaros: <font face='Courier'>validator</font>/"
        "<font face='Courier'>predicate</font>/lambdas configurados nos campos são colaboradores reais que o código deve executar; "
        "<font face='Courier'>ContextField</font> em <font face='Courier'>test_context_load_dump</font> é uma subclasse real de "
        "<font face='Courier'>fields.Integer</font> que estende o comportamento para observar o contexto. "
        "O núcleo do marshmallow não tem I/O, rede ou banco; a única dependência de serialização JSON nos testes é o "
        "<font face='Courier'>simplejson</font> real (em <font face='Courier'>tests/base.py</font>), e o <font face='Courier'>datetime</font> "
        "é usado real em todos os testes de data, exceto no caso específico de simulação de erro acima. O dublê "
        "<font face='Courier'>mockjson</font> serve só para provar o ponto de extensão sem depender do formato de saída de um módulo JSON real."
    ))

    # ---------------------------------------------------------------- Etapa 6
    story.append(PageBreak())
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
        "<font face='Courier'>Schema</font>, e seus pontos de uso em <font face='Courier'>src/marshmallow/schema.py:152-155</font> "
        "(<font face='Courier'>SchemaMeta.__init__</font>) e <font face='Courier'>src/marshmallow/fields.py:593</font> "
        "(<font face='Courier'>Nested.schema</font>)."
    ))
    story.append(code_block(
        "# src/marshmallow/class_registry.py (antes)\n"
        "_registry = {}  # type: dict[str, list[SchemaType]]\n"
        "\n"
        "def register(classname: str, cls: SchemaType) -> None:\n"
        "    module = cls.__module__\n"
        "    fullpath = f\"{module}.{classname}\"\n"
        "    if classname in _registry and not any(\n"
        "        each.__module__ == module for each in _registry[classname]\n"
        "    ):\n"
        "        _registry[classname].append(cls)\n"
        "    elif classname not in _registry:\n"
        "        _registry[classname] = [cls]\n"
        "    if fullpath not in _registry:\n"
        "        _registry.setdefault(fullpath, []).append(cls)\n"
        "    else:\n"
        "        _registry[fullpath] = [cls]\n"
        "\n"
        "def get_class(classname: str, *, all: bool = False) -> list[SchemaType] | SchemaType:\n"
        "    try:\n"
        "        classes = _registry[classname]\n"
        "    except KeyError as error:\n"
        "        raise RegistryError(\n"
        "            f\"Class with name {classname!r} was not found. ...\"\n"
        "        ) from error\n"
        "    if len(classes) > 1:\n"
        "        if all:\n"
        "            return _registry[classname]\n"
        "        raise RegistryError(\n"
        "            f\"Multiple classes with name {classname!r} were found. ...\"\n"
        "        )\n"
        "    return _registry[classname][0]\n"
        "\n"
        "# src/marshmallow/schema.py:152-155 (SchemaMeta.__init__)\n"
        "def __init__(cls, name, bases, attrs):\n"
        "    super().__init__(name, bases, attrs)\n"
        "    if name and cls.opts.register:\n"
        "        class_registry.register(name, cls)\n"
        "    cls._hooks = cls.resolve_hooks()\n"
        "\n"
        "# src/marshmallow/fields.py:593 (Nested.schema)\n"
        "schema_class = class_registry.get_class(nested, all=False)"
    ))
    story.append(H2("7.3 Diagnóstico"))
    story.extend(bullets([
        "<b>Estado global mutável compartilhado:</b> <font face='Courier'>_registry</font> é um dicionário de módulo criado uma vez no import e usado por todas as definições de Schema da aplicação e de todos os testes. Não é possível criar um registro limpo para um teste sem salvar/copiar/restaurar o dicionário global, nem executar dois cenários com o mesmo nome de classe de forma independente.",
        "<b>Acoplamento oculto via metaclass:</b> basta definir <font face='Courier'>class MySchema(Schema): pass</font> em qualquer teste para inserir duas entradas em <font face='Courier'>_registry</font> (nome curto e caminho completo). O teste não declara essa dependência; ela acontece como efeito colateral. Os testes de <font face='Courier'>test_registry.py</font> inspecionam <font face='Courier'>class_registry._registry</font> (estado privado) e contam entradas (<font face='Courier'>assert len(class_registry._registry) == reglen + 2</font>), ficando sensíveis à ordem e a execuções repetidas no mesmo processo.",
        "<b>Evidência prática no mutmut (Etapa 7):</b> ao rodar a suíte selecionada duas vezes no mesmo processo, o mutmut falhou no \"clean test\" com <font face='Courier'>tests/test_registry.py::test_serializer_class_registry_register_same_classname_different_module</font> — <font face='Courier'>assert 2 == 1</font> em <font face='Courier'>len(result)</font> (a classe de <font face='Courier'>modA</font> já estava no registro da execução anterior, somando-se à de <font face='Courier'>modB</font>) — e com <font face='Courier'>tests/test_schema.py::test_class_registry_returns_schema_type</font> — <font face='Courier'>assert SchemaClass is DefinitelyUniqueSchema</font>, pois <font face='Courier'>get_class</font> devolveu o objeto de classe da execução anterior, não o recém-definido.",
        "<b>Dificuldade de testar os casos de múltiplas classes por nome:</b> os cenários de RegistryError dependem do histórico global; testar dois cenários independentes exige manipular a chave global ou usar nomes artificiais únicos.",
    ]))
    story.append(H2("7.4 Proposta de refatoração (depois)"))
    story.append(P(
        "Extrair o estado e as operações para uma classe <font face='Courier'>ClassRegistry</font>, mantendo um registro padrão "
        "de módulo para compatibilidade com a API existente (as funções públicas <font face='Courier'>register</font>/"
        "<font face='Courier'>get_class</font> e o atributo privado <font face='Courier'>_registry</font> usado pelos testes atuais "
        "continuam funcionando como delegação ao registro padrão). Assim, o código de produção não muda sua API, e testes novos "
        "podem criar instâncias isoladas."
    ))
    story.append(code_block(
        "# src/marshmallow/class_registry.py (depois)\n"
        "class ClassRegistry:\n"
        "    \"\"\"Registro de classes Schema, com estado próprio por instância.\"\"\"\n"
        "\n"
        "    def __init__(self) -> None:\n"
        "        self._registry: dict[str, list[SchemaType]] = {}\n"
        "\n"
        "    def register(self, classname: str, cls: SchemaType) -> None:\n"
        "        module = cls.__module__\n"
        "        fullpath = f\"{module}.{classname}\"\n"
        "        if classname in self._registry and not any(\n"
        "            each.__module__ == module for each in self._registry[classname]\n"
        "        ):\n"
        "            self._registry[classname].append(cls)\n"
        "        elif classname not in self._registry:\n"
        "            self._registry[classname] = [cls]\n"
        "        if fullpath not in self._registry:\n"
        "            self._registry.setdefault(fullpath, []).append(cls)\n"
        "        else:\n"
        "            self._registry[fullpath] = [cls]\n"
        "\n"
        "    def get_class(\n"
        "        self, classname: str, *, all: bool = False\n"
        "    ) -> list[SchemaType] | SchemaType:\n"
        "        try:\n"
        "            classes = self._registry[classname]\n"
        "        except KeyError as error:\n"
        "            raise RegistryError(\n"
        "                f\"Class with name {classname!r} was not found. ...\"\n"
        "            ) from error\n"
        "        if len(classes) > 1:\n"
        "            if all:\n"
        "                return self._registry[classname]\n"
        "            raise RegistryError(\n"
        "                f\"Multiple classes with name {classname!r} were found. ...\"\n"
        "            )\n"
        "        return self._registry[classname][0]\n"
        "\n"
        "# Registro padrão: mantém a API de módulo e o acesso histórico a _registry.\n"
        "_default_registry = ClassRegistry()\n"
        "_registry = _default_registry._registry\n"
        "\n"
        "def register(classname: str, cls: SchemaType) -> None:\n"
        "    _default_registry.register(classname, cls)\n"
        "\n"
        "def get_class(classname: str, *, all: bool = False) -> list[SchemaType] | SchemaType:\n"
        "    return _default_registry.get_class(classname, all=all)"
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "Opcionalmente, num segundo passo, <font face='Courier'>SchemaMeta</font>/<font face='Courier'>Nested</font> poderiam "
        "receber um <font face='Courier'>ClassRegistry</font> via opção de Meta ou injetado em Schema, tornando também o lookup "
        "de <font face='Courier'>Nested(\"Nome\")</font> isolável; a proposta acima resolve o registro em si sem quebrar compatibilidade."
    ))
    story.append(H3("Esboço do teste que passa a ser possível"))
    story.append(code_block(
        "import pytest\n"
        "from marshmallow import Schema\n"
        "from marshmallow.class_registry import ClassRegistry\n"
        "from marshmallow.exceptions import RegistryError\n"
        "\n"
        "def test_registries_isolados_nao_compartilham_estado():\n"
        "    registry_a = ClassRegistry()\n"
        "    registry_b = ClassRegistry()\n"
        "\n"
        "    class UserSchema(Schema):\n"
        "        pass\n"
        "\n"
        "    registry_a.register(\"UserSchema\", UserSchema)\n"
        "    assert registry_a.get_class(\"UserSchema\") is UserSchema\n"
        "    with pytest.raises(RegistryError):\n"
        "        registry_b.get_class(\"UserSchema\")  # b não vê o registro de a\n"
        "\n"
        "def test_nomes_duplicados_em_modulos_diferentes():\n"
        "    registry = ClassRegistry()\n"
        "    ClassA = type(\"DupSchema\", (Schema,), {\"__module__\": \"modA\"})\n"
        "    ClassB = type(\"DupSchema\", (Schema,), {\"__module__\": \"modB\"})\n"
        "    registry.register(\"DupSchema\", ClassA)\n"
        "    registry.register(\"DupSchema\", ClassB)\n"
        "    with pytest.raises(RegistryError, match=\"Multiple classes\"):\n"
        "        registry.get_class(\"DupSchema\")\n"
        "    assert registry.get_class(\"DupSchema\", all=True) == [ClassA, ClassB]\n"
        "    assert registry.get_class(\"modA.DupSchema\") is ClassA\n"
        "    assert registry.get_class(\"modB.DupSchema\") is ClassB"
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "Antes da refatoração, os mesmos cenários exigiriam salvar/restaurar <font face='Courier'>class_registry._registry</font> "
        "(ou depender de ordem de importação) e nomes únicos por teste; depois, cada teste usa um <font face='Courier'>ClassRegistry()</font> "
        "novo, sem fixture de limpeza, sem poluição global e seguro para paralelismo e reexecução no mesmo processo."
    ))

    # ---------------------------------------------------------------- Etapa 7
    story.append(PageBreak())
    story.append(H1("8. Etapa 7 — Contribuição: novos testes"))
    story.append(H2("8.1 Justificativa da escolha"))
    story.append(P(
        "O alvo escolhido foi a classe utilitária <b>OrderedSet</b> (<font face='Courier'>src/marshmallow/orderedset.py</font>) — "
        "na prática, o conjunto de seus métodos públicos (<font face='Courier'>__reversed__</font>, <font face='Courier'>pop</font>, "
        "<font face='Courier'>discard</font>, <font face='Courier'>__repr__</font>, <font face='Courier'>__eq__</font>, além de "
        "<font face='Courier'>add</font>/<font face='Courier'>__iter__</font>/<font face='Courier'>__init__</font> usados como apoio). "
        "A escolha se justifica pelos números das etapas anteriores:"
    ))
    story.extend(bullets([
        "<b>Maior lacuna de cobertura da Etapa 3:</b> <font face='Courier'>orderedset.py</font> tinha C0 68,52 % (17 linhas "
        "descobertas), C1 55,56 % e cobertura combinada <b>65,28 %</b> — sozinho respondia por 17 das 33 linhas descobertas do "
        "projeto (51,5 %) e 8 dos 16 branches. Todas as lacunas estavam em <font face='Courier'>__reversed__</font> (60–64), "
        "<font face='Courier'>pop</font> (67–71), <font face='Courier'>repr</font> vazio (75), <font face='Courier'>__eq__</font> com "
        "OrderedSet (79–80), <font face='Courier'>discard</font> com chave ausente (47→−46), além do bloco "
        "<font face='Courier'>if __name__ == \"__main__\"</font> (85–89).",
        "<b>Relevância funcional:</b> OrderedSet é o <font face='Courier'>set_class</font> padrão de Schema "
        "(<font face='Courier'>schema.py:309</font>) e é usado para preservar a ordem declarada dos campos e em "
        "<font face='Courier'>only</font>/<font face='Courier'>exclude</font> de Schema e Nested; "
        "<font face='Courier'>test_fields.py</font> chega a declará-lo explicitamente (<font face='Courier'>set_class = OrderedSet</font>). "
        "Apesar disso, não havia arquivo de teste dedicado e os métodos <font face='Courier'>pop</font> e "
        "<font face='Courier'>__reversed__</font>, que fazem parte da API pública de um MutableSet, nunca eram chamados pela suíte.",
        "<b>Baixo acoplamento (Etapa 4):</b> CBO = 1 (apenas <font face='Courier'>collections.abc.MutableSet</font>), LCOM 7 / "
        "LCOM4 3, WMC 20 — fácil de testar isoladamente, sem dublês.",
        "<b>Métodos mal cobertos e com defeitos latentes:</b> a leitura de <font face='Courier'>__eq__</font> revelou dois "
        "comportamentos questionáveis (abaixo), que só aparecem quando se testam os métodos não cobertos.",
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
    story.append(Spacer(1, 5))
    story.extend(figure(FIG / "fig_orderedset_cov.png", CONTENT_W * 0.66, "Figura 12 — Cobertura de orderedset.py antes e depois dos novos testes."))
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
    story.append(code_block(
        "def __eq__(self, other):\n"
        "    if isinstance(other, OrderedSet):\n"
        "        return len(self) == len(other) and list(self) == list(other)\n"
        "    return set(self) == set(other)"
    ))
    story.append(Spacer(1, 4))
    story.extend(bullets([
        "<b>Defeito 1 — TypeError ao comparar com não iterável.</b> <font face='Courier'>OrderedSet([\"a\"]) == 42</font> executa "
        "<font face='Courier'>set(other)</font> → <font face='Courier'>set(42)</font> → <font face='Courier'>TypeError: 'int' object "
        "is not iterable</font>. O contrato de <font face='Courier'>__eq__</font> em Python espera "
        "<font face='Courier'>NotImplemented</font>/<font face='Courier'>False</font> para tipos incompatíveis (como "
        "<font face='Courier'>set([1]) == 42</font> → False). Caso que evidencia: "
        "<font face='Courier'>test_eq_non_iterable_returns_false_instead_of_raising</font> (xfail estrito).",
        "<b>Defeito 2 — igualdade com listas/strings.</b> A conversão <font face='Courier'>set(other)</font> em qualquer iterável "
        "faz <font face='Courier'>OrderedSet([\"a\", \"b\"]) == [\"a\", \"b\"]</font> retornar True (e "
        "<font face='Courier'>OrderedSet(\"ab\") == \"ab\"</font> também), embora <font face='Courier'>set([\"a\", \"b\"]) == "
        "[\"a\", \"b\"]</font> seja False. Um OrderedSet não deveria se declarar igual a uma lista/string; o fallback deveria "
        "comparar apenas com <font face='Courier'>collections.abc.Set</font> (ou retornar <font face='Courier'>NotImplemented</font>). "
        "Caso que evidencia: <font face='Courier'>test_eq_list_is_not_set_equality</font> (xfail estrito).",
    ]))
    story.append(P(
        "Os testes xfail mantêm a suíte verde (os casos falham como esperado) e falham com <font face='Courier'>XPASS(strict)</font> "
        "se os defeitos forem corrigidos, forçando a atualização do teste."
    ))

    # ---------------------------------------------------------------- Bônus
    story.append(H1("9. Bônus — Teste de mutação e contribuição externa"))
    story.append(H2("9.1 O que é teste de mutação?"))
    story.append(P(
        "O <b>teste de mutação</b> avalia a qualidade dos testes introduzindo pequenas alterações deliberadas no código de produção — "
        "os <b>mutantes</b> — e executando a suíte contra cada um. Um mutante é <b>morto</b> quando algum teste falha por causa da "
        "alteração; é <b>sobrevivente</b> quando a suíte continua passando (indicando asserção fraca ou ausente); fica <b>sem testes</b> "
        "quando nenhum teste executa a linha mutada; e pode terminar em <b>timeout</b> (por exemplo, um laço infinito induzido pela mutação). "
        "A <b>taxa de mutação</b> é a proporção de mutantes mortos em relação ao total. Diferentemente da cobertura, que mede execução, "
        "o teste de mutação mede a capacidade das asserções de detectar defeitos."
    ))
    story.append(P(
        "Foi usado o <b>mutmut 3.10.0</b>, com <font face='Courier'>source_paths = src/marshmallow</font>, "
        "<font face='Courier'>only_mutate = src/marshmallow/orderedset.py</font> (59 mutantes gerados) e seleção controlada de testes: "
        "<font face='Courier'>tests/test_fields.py</font> e <font face='Courier'>tests/test_options.py</font> antes (testes existentes "
        "que exercitam OrderedSet via Schema) e o mesmo conjunto mais <font face='Courier'>tests/test_orderedset.py</font> depois. "
        "A suíte completa não foi usada no mutmut porque o estado global de <font face='Courier'>class_registry</font> (Etapa 6) quebra "
        "a reexecução de <font face='Courier'>test_registry.py</font>/<font face='Courier'>test_schema.py</font> no mesmo processo do runner."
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
    story.append(Spacer(1, 4))
    story.extend(figure(FIG / "fig_mutacao.png", CONTENT_W * 0.72, "Figura 13 — Mutantes de orderedset.py antes e depois dos novos testes."))
    story.append(P(
        "Antes, 50,8 % dos mutantes foram mortos (30/59) e, entre os executados, 81,1 % (30/37); 22 mutantes ficaram sem teste algum, "
        "exatamente nas linhas descobertas (<font face='Courier'>__reversed__</font>, <font face='Courier'>pop</font>, "
        "<font face='Courier'>__repr__</font> vazio, <font face='Courier'>__eq__</font>) — mutação e cobertura concordam na direção. "
        "Na primeira execução depois dos testes novos, dois mutantes sobreviveram mesmo com as linhas já cobertas:"
    ))
    story.extend(bullets([
        "<font face='Courier'>discard__mutmut_6</font>: <font face='Courier'>next[1] = prev</font> → "
        "<font face='Courier'>next[1] = None</font> (quebra o elo para trás). Não era detectado porque os testes iteravam apenas "
        "para frente após discard.",
        "<font face='Courier'>pop__mutmut_4</font>: mensagem <font face='Courier'>KeyError(\"set is empty\")</font> alterada para "
        "<font face='Courier'>\"XXset is emptyXX\"</font>; o <font face='Courier'>match=\"set is empty\"</font> era busca por substring "
        "e continuava casando. Um mutante <font face='Courier'>discard__mutmut_7</font> (<font face='Courier'>next[2] = prev</font>) "
        "causou timeout (laço infinito ao iterar).",
    ]))
    story.append(P(
        "Os testes foram reforçados: <font face='Courier'>test_discard_removes_and_absent_is_noop</font> passou a verificar "
        "<font face='Courier'>reversed()</font> após a remoção; <font face='Courier'>test_pop_last</font> passou a fazer um segundo "
        "<font face='Courier'>pop()</font>; e <font face='Courier'>test_pop_empty_raises_key_error</font> passou a comparar "
        "<font face='Courier'>excinfo.value.args == (\"set is empty\",)</font>. A execução final matou <b>59/59 mutantes</b> (100 %), "
        "sem sobreviventes, timeouts ou mutantes sem teste."
    ))
    story.append(callout(
        "Cobertura × mutação:",
        "a cobertura subiu de 65,28 % para 91,67 % (combinada), mas a mudança mais informativa veio da mutação: já com "
        "<font face='Courier'>discard</font> e <font face='Courier'>pop</font> cobertos (linhas executadas), dois mutantes sobreviveram "
        "porque as asserções não observavam o elo reverso nem o conteúdo exato da mensagem de erro. Cobertura de linhas/branches é "
        "condição necessária, mas não suficiente para garantir o oráculo; os mutantes sobreviventes apontaram exatamente as asserções "
        "fracas, e o reforço delas elevou a taxa de mutação de 50,8 % para 100 % sem ampliar o número de linhas cobertas.",
    ))
    story.append(H2("9.3 Contribuição externa"))
    story.append(P(
        "O patch pronto para contribuição está em <font face='Courier'>testes-novos/0001-adiciona-testes-orderedset.patch</font> "
        "(arquivo novo <font face='Courier'>tests/test_orderedset.py</font>, aplicável com <font face='Courier'>git apply</font>, "
        "validado com <font face='Courier'>git apply --check</font>). Ele segue as convenções do projeto (pytest, "
        "<font face='Courier'>tests/test_*.py</font>, nomes <font face='Courier'>test_*</font>, sem dependências novas) e pode ser "
        "enviado como PR ao repositório <font face='Courier'>marshmallow-code/marshmallow</font>. <b>O PR ainda não foi aberto</b> "
        "porque este ambiente não tem credenciais/autorização de push no repositório original; o patch e o teste executável ficam "
        "prontos para abertura manual."
    ))

    # ---------------------------------------------------------------- Conclusões
    story.append(PageBreak())
    story.append(H1("10. Conclusões e recomendações"))
    story.append(P(
        "A análise integrada das sete etapas permite uma leitura coerente da qualidade do marshmallow e dos seus testes:"
    ))
    story.extend(bullets([
        "<b>Suíte madura e eficiente:</b> 1.195 testes aprovados em 11,44 s (Python 3.12.3), sem falhas; pirâmide equilibrada "
        "(69,4 % dos casos em unidade; 30,6 % em integração; 0 % sistema, esperado para biblioteca pura).",
        "<b>Cobertura alta e concentrada:</b> C0 98,18 %, C1 97,13 %, combinada 97,93 %, com 51 de 63 classes em 100 %. As lacunas "
        "estão em pontos específicos: <font face='Courier'>orderedset.py</font> (maior lacuna), caminhos de erro de "
        "<font face='Courier'>fields.py</font> e ramos defensivos/incomuns de <font face='Courier'>schema.py</font>.",
        "<b>Hotspot estrutural em Schema:</b> a classe concentra CBO 15, LCOM 204, WMC 151 e CC máxima 24, além de métodos com "
        "muitos branches. Recomenda-se extrair responsabilidades de <font face='Courier'>_deserialize</font>, "
        "<font face='Courier'>_init_fields</font> e <font face='Courier'>_invoke_field_validators</font> em funções/classes menores "
        "e adicionar testes direcionados aos ramos hoje descobertos.",
        "<b>Testabilidade comprometida pelo registro global:</b> <font face='Courier'>class_registry._registry</font> é estado "
        "global mutável que vaza entre testes e quebra reexecução no mesmo processo (evidenciado no mutmut). A refatoração com "
        "<font face='Courier'>ClassRegistry</font> instanciável remove o acoplamento oculto sem quebrar a API pública.",
        "<b>Qualidade dos testes além da cobertura:</b> a leitura de 20 testes mostrou boa adesão a FIRST, mas revelou oráculo fraco "
        "em <font face='Courier'>test_render_module</font>, testes multicomportamento/pouco granulares (#5, #20) e uso de dublês "
        "enxuto e adequado (apenas dois stubs, nenhum mock).",
        "<b>Contribuição efetiva:</b> os 12 novos testes para <font face='Courier'>OrderedSet</font> elevaram a cobertura combinada "
        "do arquivo de 65,28 % para 91,67 %, documentaram dois defeitos reais de <font face='Courier'>__eq__</font> e levaram a "
        "taxa de mutação de 50,8 % para 100 % (59/59 mutantes mortos).",
    ]))
    story.append(H3("Próximos passos sugeridos"))
    story.extend(bullets([
        "Implementar a refatoração de <font face='Courier'>ClassRegistry</font> e migrar <font face='Courier'>SchemaMeta</font>/"
        "<font face='Courier'>Nested</font> para injeção explícita em uma etapa futura, com testes de isolamento.",
        "Corrigir <font face='Courier'>OrderedSet.__eq__</font> (retornar <font face='Courier'>NotImplemented</font> para não "
        "iteráveis e comparar com <font face='Courier'>collections.abc.Set</font>) e atualizar os testes xfail.",
        "Adicionar testes para as lacunas restantes de <font face='Courier'>fields.py</font> (<font face='Courier'>String</font> com "
        "bytes inválidos, <font face='Courier'>Mapping.__init__</font>, guardas de <font face='Courier'>Url</font>/"
        "<font face='Courier'>Email</font>, <font face='Courier'>Enum(by_value=...)</font>) e para os métodos não coletados em "
        "<font face='Courier'>MySchema</font>.",
        "Incorporar mutação (mutmut) e cobertura com limites mínimos em CI, começando pelos módulos com maior complexidade/risco.",
    ]))

    # ---------------------------------------------------------------- Reprodutibilidade
    story.append(H1("11. Reprodutibilidade e artefatos"))
    story.append(P(
        "Todos os números deste relatório podem ser reproduzidos a partir dos scripts e artefatos do projeto:"
    ))
    repro_rows = [
        ["Etapa 1 – ambiente", ".venv/bin/python scripts/ambiente.py", "analise/ambiente.txt"],
        ["Etapa 1 – suíte + cobertura", "cd marshmallow && COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v -p no:cacheprovider --cov=marshmallow --cov-branch --cov-report=term-missing --cov-report=xml:../analise/cobertura.xml --cov-report=json:../analise/coverage.json -o junit_family=legacy --junitxml=../analise/resultados.xml", "analise/suite.log, resultados.xml, cobertura.xml, coverage.json"],
        ["Etapa 2 – inventário/classificação", ".venv/bin/python scripts/inventario_testes.py && .venv/bin/python scripts/classificar_testes.py", "analise/inventario-testes.csv"],
        ["Etapa 3 – cobertura por classe", ".venv/bin/python scripts/cobertura_classes.py", "analise/cobertura-classes.csv"],
        ["Etapa 4 – métricas de projeto", ".venv/bin/python scripts/metricas_projeto.py", "analise/metricas-classes.csv, metricas-metodos.csv, metricas-resumo.txt"],
        ["Etapa 5–6 – leitura e testabilidade", "análise qualitativa documentada nos relatórios específicos", "relatorio/LEITURA_QUALITATIVA_TESTES.md, relatorio/TESTABILIDADE.md"],
        ["Etapa 7 – novos testes", "cp testes-novos/test_orderedset.py marshmallow/tests/ && cd marshmallow && ../.venv/bin/python -m pytest -q -p no:cacheprovider", "testes-novos/test_orderedset.py, 0001-adiciona-testes-orderedset.patch"],
        ["Bônus – mutação", "mutmut run --max-children 4 (config em relatorio/CONTRIBUICAO_NOVOS_TESTES.md)", "analise/mutacao-antes/depois.log, resultados, *-cicd.json"],
        ["Relatório e slides", ".venv/bin/python scripts/gerar_figuras.py && .venv/bin/python scripts/gerar_relatorio_pdf.py && .venv/bin/python scripts/gerar_slides.py", "relatorio/RELATORIO_FINAL.pdf, slides/APRESENTACAO.pptx/.pdf"],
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
