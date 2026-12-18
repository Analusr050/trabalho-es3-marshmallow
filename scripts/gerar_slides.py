from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "analise" / "figuras"
OUT_DIR = ROOT / "slides"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PPTX_PATH = OUT_DIR / "APRESENTACAO.pptx"

NAVY = RGBColor(0x0F, 0x27, 0x40)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
BLUE = RGBColor(0x3B, 0x82, 0xA0)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
RED = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
INK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
LIGHT2 = RGBColor(0xE2, 0xE8, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CODE_BG = RGBColor(0x11, 0x1B, 0x2B)
CODE_FG = RGBColor(0xE2, 0xE8, 0xF0)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def new_slide() -> object:
    return prs.slides.add_slide(BLANK)


def rect(slide, left, top, width, height, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    item = slide.shapes.add_shape(shape, left, top, width, height)
    item.fill.solid()
    item.fill.fore_color.rgb = fill
    if line is None:
        item.line.fill.background()
    else:
        item.line.color.rgb = line
    return item


def text_box(
    slide,
    text,
    left,
    top,
    width,
    height,
    size=16,
    bold=False,
    color=INK,
    align=PP_ALIGN.LEFT,
    font="Calibri",
    anchor=MSO_ANCHOR.TOP,
):
    shape = slide.shapes.add_textbox(left, top, width, height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.05)
    frame.margin_right = Inches(0.05)
    frame.margin_top = Inches(0.03)
    frame.margin_bottom = Inches(0.03)
    frame.vertical_anchor = anchor
    para = frame.paragraphs[0]
    para.alignment = align
    run = para.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    return shape


def header(slide, title, tag="", index=None):
    rect(slide, 0, 0, prs.slide_width, Inches(0.86), NAVY)
    rect(slide, 0, Inches(0.86), prs.slide_width, Inches(0.06), TEAL)
    text_box(slide, title, Inches(0.5), Inches(0.16), Inches(9.9), Inches(0.58), size=25, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if tag:
        text_box(slide, tag, Inches(10.45), Inches(0.23), Inches(2.45), Inches(0.45), size=13, bold=True, color=RGBColor(0x7D, 0xD3, 0xD2), align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    if index is not None:
        text_box(slide, f"{index:02d}", Inches(12.55), Inches(7.02), Inches(0.55), Inches(0.3), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
        text_box(slide, "Raio-X do Projeto Marshmallow · ES3", Inches(0.5), Inches(7.02), Inches(6.0), Inches(0.3), size=10, color=MUTED)


def bullets(slide, items, left, top, width, height, size=15, color=INK, space=7):
    shape = slide.shapes.add_textbox(left, top, width, height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.05)
    frame.margin_right = Inches(0.05)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        if isinstance(item, tuple):
            level, content = item
        else:
            level, content = 0, item
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.level = level
        para.space_after = Pt(space)
        prefix = "• " if level == 0 else "– "
        run = para.add_run()
        run.text = prefix + content
        run.font.size = Pt(size - (2 if level else 0))
        run.font.color.rgb = color if level == 0 else MUTED
        run.font.name = "Calibri"
        run.font.bold = False
    return shape


def image_fit(slide, path, left, top, width, height, border=True):
    with Image.open(path) as pic:
        pw, ph = pic.size
    scale = min(width / pw, height / ph)
    w = int(pw * scale)
    h = int(ph * scale)
    x = left + (width - w) // 2
    y = top + (height - h) // 2
    if border:
        rect(slide, x - Inches(0.04), y - Inches(0.04), w + Inches(0.08), h + Inches(0.08), WHITE, line=LIGHT2)
    slide.shapes.add_picture(str(path), x, y, w, h)


def cards(slide, items, top, left=Inches(0.55), right=Inches(0.55), height=Inches(1.12), gap=Inches(0.16)):
    total_w = prs.slide_width - left - right
    n = len(items)
    card_w = int((total_w - gap * (n - 1)) / n)
    for i, (value, label) in enumerate(items):
        x = left + i * (card_w + gap)
        rect(slide, x, top, card_w, height, LIGHT, line=LIGHT2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        rect(slide, x, top, Inches(0.07), height, TEAL)
        text_box(slide, value, x + Inches(0.16), top + Inches(0.08), card_w - Inches(0.22), Inches(0.52), size=22, bold=True, color=NAVY)
        text_box(slide, label, x + Inches(0.16), top + Inches(0.62), card_w - Inches(0.22), Inches(0.4), size=10.5, color=MUTED)


def table(slide, rows, left, top, width, height, col_widths=None, font_size=11, header_size=11):
    nrows = len(rows)
    ncols = len(rows[0])
    shape = slide.shapes.add_table(nrows, ncols, left, top, width, height)
    grid = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            grid.columns[i].width = int(width * cw / total)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = grid.cell(r, c)
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else LIGHT
            tf = cell.text_frame
            tf.word_wrap = True
            para = tf.paragraphs[0]
            para.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = para.add_run()
            run.text = str(value)
            run.font.size = Pt(header_size if r == 0 else font_size)
            run.font.bold = r == 0
            run.font.name = "Calibri"
            run.font.color.rgb = WHITE if r == 0 else INK
    return shape


def code_box(slide, code, left, top, width, height, size=10.5, title=None):
    rect(slide, left, top, width, height, CODE_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    y = top + Inches(0.08)
    if title:
        text_box(slide, title, left + Inches(0.14), y, width - Inches(0.28), Inches(0.28), size=10, bold=True, color=RGBColor(0x7D, 0xD3, 0xD2), font="Consolas")
        y += Inches(0.3)
    shape = slide.shapes.add_textbox(left + Inches(0.12), y, width - Inches(0.24), height - (y - top) - Inches(0.08))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    lines = code.strip("\n").split("\n")
    for i, line in enumerate(lines):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.space_after = Pt(0)
        run = para.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.name = "Consolas"
        run.font.color.rgb = CODE_FG


def slide_title():
    slide = new_slide()
    rect(slide, 0, 0, prs.slide_width, prs.slide_height, NAVY)
    rect(slide, Inches(0.75), Inches(1.55), Inches(0.12), Inches(2.55), TEAL)
    text_box(slide, "Raio-X do Projeto Marshmallow", Inches(1.1), Inches(1.45), Inches(11.2), Inches(1.1), size=44, bold=True, color=WHITE)
    text_box(slide, "Testes, cobertura e métricas de projeto em código real", Inches(1.12), Inches(2.55), Inches(11.0), Inches(0.6), size=22, color=RGBColor(0xBF, 0xDB, 0xE4))
    text_box(slide, "Engenharia de Software III · Trabalho Prático de Testes", Inches(1.12), Inches(3.35), Inches(10.0), Inches(0.45), size=17, color=RGBColor(0x7D, 0xD3, 0xD2), bold=True)
    text_box(slide, "marshmallow 4.4.0 · commit 6467453a · branch dev · licença MIT", Inches(1.12), Inches(3.82), Inches(10.0), Inches(0.4), size=14, color=RGBColor(0xCB, 0xD5, 0xE1))
    items = [
        ("1.195", "testes aprovados"),
        ("98,18 %", "cobertura C0"),
        ("97,13 %", "cobertura C1"),
        ("63", "classes analisadas"),
    ]
    left = Inches(1.12)
    for value, label in items:
        rect(slide, left, Inches(5.15), Inches(2.5), Inches(1.05), RGBColor(0x1A, 0x36, 0x54), shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        text_box(slide, value, left + Inches(0.18), Inches(5.22), Inches(2.15), Inches(0.5), size=23, bold=True, color=WHITE)
        text_box(slide, label, left + Inches(0.18), Inches(5.73), Inches(2.15), Inches(0.32), size=11, color=RGBColor(0xBF, 0xDB, 0xE4))
        left += Inches(2.68)


def slide_project():
    slide = new_slide()
    header(slide, "Projeto e versão fixada", "Etapa 0", 2)
    cards(slide, [
        ("4.4.0", "versão da biblioteca"),
        ("6467453a", "commit fixado"),
        ("1.811", "statements de produção"),
        ("63", "classes analisadas"),
        ("230", "métodos/funções"),
    ], Inches(1.08), height=Inches(1.02))
    bullets(slide, [
        "Biblioteca Python de serialização e desserialização de tipos complexos, open source e licença MIT.",
        "Commit 6467453a50008eb489713c61875ba6645646b305 na branch dev, 19 commits após a tag 4.4.0.",
        "Código de produção em src/marshmallow/ (14 arquivos, 10 com classes) e suíte em tests/.",
        "Suíte com 12 arquivos executados pelo pytest, 653 métodos test_* e 9.827 linhas de teste.",
        "Artefatos reproduzíveis: scripts/ gera analise/, relatorio/ e figuras a partir da versão fixada.",
    ], Inches(0.6), Inches(2.5), Inches(12.1), Inches(3.7), size=16, space=10)
    rect(slide, Inches(0.6), Inches(6.15), Inches(12.1), Inches(0.64), LIGHT, line=LIGHT2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text_box(slide, "Todo número do trabalho é reproduzível a partir do commit fixado e dos scripts versionados.", Inches(0.8), Inches(6.27), Inches(11.7), Inches(0.4), size=13, bold=True, color=TEAL)


def slide_suite():
    slide = new_slide()
    header(slide, "Etapa 1 — Build e execução da suíte", "Etapa 1", 3)
    bullets(slide, [
        "1.195 testes aprovados em 11,44 s, sem falhas, erros ou testes pulados.",
        "Ambiente: Python 3.12.3, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0.",
        "Dependências extras da suíte: simplejson 4.3.0 e radon 6.0.1 para métricas.",
        "Artefatos brutos: analise/suite.log, resultados.xml, cobertura.xml, coverage.json e .coverage.",
        "Registro de ambiente em analise/ambiente.txt com SHA-256 de cada arquivo de código e teste.",
        "O clone do projeto é ignorado pelo Git do grupo; a versão fixada é documentada no README.",
    ], Inches(0.6), Inches(1.3), Inches(6.55), Inches(4.9), size=15, space=11)
    image_fit(slide, FIG / "fig_suite_casos.png", Inches(7.3), Inches(1.25), Inches(5.5), Inches(4.2))
    code_box(slide, "cd marshmallow\nCOVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \\\n  -p no:cacheprovider --cov=marshmallow --cov-branch \\\n  --cov-report=term-missing --cov-report=xml:../analise/cobertura.xml \\\n  --cov-report=json:../analise/coverage.json -o junit_family=legacy \\\n  --junitxml=../analise/resultados.xml | tee ../analise/suite.log", Inches(7.3), Inches(5.65), Inches(5.5), Inches(1.25), size=8.5)


def slide_pyramid():
    slide = new_slide()
    header(slide, "Etapa 2 — Pirâmide de testes", "Etapa 2", 4)
    rows = [
        ["Nível", "Métodos", "%", "Casos", "%"],
        ["Unidade", "371", "56,8 %", "829", "69,4 %"],
        ["Integração", "282", "43,2 %", "366", "30,6 %"],
        ["Sistema", "0", "0,0 %", "0", "0,0 %"],
        ["Total", "653", "100 %", "1.195", "100 %"],
    ]
    table(slide, rows, Inches(0.6), Inches(1.3), Inches(6.1), Inches(2.35), col_widths=[1.6, 1.0, 0.9, 1.0, 0.9], font_size=12, header_size=12)
    bullets(slide, [
        "Classificação por escopo predominante do arquivo/classe, já que a suíte não usa marcadores de nível.",
        "Casos inflados por @pytest.mark.parametrize: 653 métodos viram 1.195 casos executados.",
        "Base próxima de 70/20/10 por casos (69,4 % / 30,6 % / 0 %); em métodos fica 56,8 % / 43,2 % / 0 %.",
        "Sistema = 0 é esperado: biblioteca pura, sem rede, banco, CLI ou interface externa.",
        "Achado: 5 métodos test_* em MySchema (tests/test_schema.py:1660–1739) não são coletados pelo pytest.",
    ], Inches(0.6), Inches(3.95), Inches(6.35), Inches(2.85), size=13.5, space=7)
    image_fit(slide, FIG / "fig_piramide.png", Inches(7.15), Inches(1.25), Inches(5.65), Inches(5.25))


def slide_coverage():
    slide = new_slide()
    header(slide, "Etapa 3 — Cobertura de comandos e branches", "Etapa 3", 5)
    cards(slide, [
        ("98,18 %", "C0 · 1.778 / 1.811 statements"),
        ("97,13 %", "C1 · 542 / 558 branches"),
        ("97,93 %", "cobertura combinada"),
        ("51 / 63", "classes com C0 e C1 = 100 %"),
    ], Inches(1.08), height=Inches(1.02))
    bullets(slide, [
        "10 de 14 arquivos têm C0 = 100 %; 9 arquivos têm C0 e C1 = 100 %.",
        "89 linhas excluídas do denominador: TYPE_CHECKING, @typing.overload e stubs abstratos/protocolos.",
        "Sem exclusões abusivas: nenhum # pragma: no cover no código de produção.",
        "33 linhas descobertas, 16 branches não cobertos e 12 branches parciais.",
        "Toda a lacuna está concentrada em 5 arquivos: orderedset.py, fields.py, schema.py, decorators.py e validate.py.",
        "Maior lacuna: orderedset.py com 65,28 % combinada (17 das 33 linhas descobertas).",
    ], Inches(0.6), Inches(2.45), Inches(7.65), Inches(4.3), size=15, space=10)
    image_fit(slide, FIG / "fig_cobertura_donut.png", Inches(8.6), Inches(2.35), Inches(4.2), Inches(4.4))


def slide_gaps():
    slide = new_slide()
    header(slide, "Etapa 3 — Onde estão as lacunas", "Etapa 3", 6)
    rows = [
        ["Arquivo", "C0", "C1", "Combinada", "Linhas", "Branches"],
        ["orderedset.py", "68,52 %", "55,56 %", "65,28 %", "17", "8"],
        ["fields.py", "98,62 %", "98,39 %", "98,57 %", "11", "4"],
        ["schema.py", "99,07 %", "98,05 %", "98,81 %", "4", "3"],
        ["decorators.py", "100,00 %", "75,00 %", "97,44 %", "0", "1"],
        ["validate.py", "99,63 %", "100,00 %", "99,70 %", "1", "0"],
        ["Total do projeto", "98,18 %", "97,13 %", "97,93 %", "33", "16"],
    ]
    table(slide, rows, Inches(0.6), Inches(1.35), Inches(6.4), Inches(3.35), col_widths=[1.8, 1.0, 1.0, 1.15, 0.8, 0.9], font_size=11.5, header_size=11.5)
    bullets(slide, [
        "orderedset.py: métodos públicos nunca chamados pela suíte (__reversed__, pop, __repr__, __eq__) e bloco __main__.",
        "fields.py: caminhos raros de erro (bytes UTF-8 inválidos, keys/values inválidos, guardas de Url/Email, Enum(by_value=...)).",
        "schema.py: ramos defensivos/inalcançáveis e fallback de campo declarado não carregado.",
        "validate.py: apenas And._repr_args; decorators.py: ramo defensivo de set_hook.",
    ], Inches(0.6), Inches(4.9), Inches(6.5), Inches(1.95), size=12.5, space=5)
    image_fit(slide, FIG / "fig_cobertura_lacunas.png", Inches(7.25), Inches(1.4), Inches(5.55), Inches(5.2))


def slide_metrics():
    slide = new_slide()
    header(slide, "Etapa 4 — Métricas de projeto", "Etapa 4", 7)
    cards(slide, [
        ("63", "classes analisadas"),
        ("230", "métodos/funções"),
        ("3,16", "CC média · máx. 24"),
        ("5,16", "LCOM médio"),
        ("2,32", "CBO médio · máx. 15"),
    ], Inches(1.08), height=Inches(1.02))
    bullets(slide, [
        "Definições do livro: LCOM1 de Chidamber & Kemerer, LCOM4 complementar, CBO e complexidade ciclomática de McCabe.",
        "CC via radon 6.0.1: 200 de 230 métodos (87 %) com CC ≤ 5 (rank A); 7 em rank C e 1 em rank D.",
        "Coesão: 46 de 63 classes com LCOM = 0; baixo acoplamento em 9 classes com CBO = 0.",
        "Hotspots: Schema (CBO 15, LCOM 204, WMC 151, CC máx. 24), Field (LCOM 63) e Mapping (CC 18).",
    ], Inches(0.6), Inches(2.5), Inches(6.35), Inches(3.9), size=14, space=9)
    image_fit(slide, FIG / "fig_cc_top.png", Inches(7.1), Inches(2.45), Inches(5.7), Inches(3.85))


def slide_hotspots():
    slide = new_slide()
    header(slide, "Etapa 4 — Hotspots estruturais", "Etapa 4", 8)
    rows = [
        ["Método", "Arquivo", "CC", "Rank"],
        ["Schema._deserialize", "schema.py", "24", "D"],
        ["Schema._init_fields", "schema.py", "19", "C"],
        ["Mapping._deserialize", "fields.py", "18", "C"],
        ["Schema._invoke_field_validators", "schema.py", "17", "C"],
        ["Nested.schema", "fields.py", "13", "C"],
        ["Schema._do_load", "schema.py", "13", "C"],
        ["merge_errors", "error_store.py", "12", "C"],
        ["Mapping._serialize", "fields.py", "11", "C"],
    ]
    table(slide, rows, Inches(0.6), Inches(1.3), Inches(6.55), Inches(3.4), col_widths=[2.5, 1.5, 0.7, 0.7], font_size=11, header_size=11)
    bullets(slide, [
        "Schema concentra simultaneamente o maior CBO (15), LCOM (204), WMC (151) e CC (24): hotspot central da biblioteca.",
        "Field (LCOM 63, CBO 3) e Mapping (LCOM 0, CBO 7, CC 18) aparecem em seguida.",
        "OrderedSet tem CBO 1, LCOM 7 (LCOM4 3) e WMC 20: baixo acoplamento e fácil de testar isoladamente.",
        "Os métodos mais complexos coincidem com lacunas de cobertura da Etapa 3.",
    ], Inches(0.6), Inches(4.85), Inches(6.6), Inches(2.0), size=12.5, space=5)
    image_fit(slide, FIG / "fig_lcom_top.png", Inches(7.35), Inches(1.3), Inches(5.45), Inches(2.65))
    image_fit(slide, FIG / "fig_cbo_top.png", Inches(7.35), Inches(4.1), Inches(5.45), Inches(2.65))


def slide_qualitative():
    slide = new_slide()
    header(slide, "Etapa 5 — Leitura qualitativa dos testes", "Etapa 5", 9)
    cards(slide, [
        ("20", "métodos na amostra"),
        ("14 / 6", "unidade / integração"),
        ("2", "mecanismos de dublê"),
        ("0", "mocks na suíte"),
    ], Inches(1.08), height=Inches(1.02))
    bullets(slide, [
        "Amostra estratificada intencional: 12 arquivos, ~3 % dos 653 métodos, 14 unidade e 6 integração.",
        "FIRST: Fast em todos; Repeatable na maioria; Self-validating em todos; Timely rastreável em parte.",
        "Ressalvas: #12 depende de class_registry global (isolamento/repetibilidade); #16 tem oráculo fraco; #19 usa patch global; #20 acumula seis hooks em um método.",
        "Dublês: mockjson é stub; MockDateTimeOSError/OverflowError são stubs sabotadores; não há mock, fake ou dummy.",
        "Demais objetos (UserSchema, validadores, campos customizados) são colaboradores reais, não dublês.",
    ], Inches(0.6), Inches(2.45), Inches(7.5), Inches(4.35), size=14, space=8)
    image_fit(slide, FIG / "fig_first.png", Inches(8.35), Inches(2.45), Inches(4.45), Inches(4.2))


def slide_testability():
    slide = new_slide()
    header(slide, "Etapa 6 — Testabilidade e refatoração", "Etapa 6", 10)
    bullets(slide, [
        "Trecho: src/marshmallow/class_registry.py (registro global _registry), usado por SchemaMeta.__init__ e Nested.schema.",
        "Problema: estado global mutável compartilhado por toda a suíte; basta declarar uma classe Schema para alterar o registro.",
        "Acoplamento oculto via metaclass: testes precisam inspecionar/limpar _registry e ficam dependentes de ordem.",
        "Evidência no mutmut: reexecução no mesmo processo quebrou test_registry e test_schema por estado residual.",
        "Princípios: Inversão de Dependência, dependências explícitas, encapsulamento e isolamento (FIRST).",
        "Proposta: classe ClassRegistry instanciável, com registro padrão de módulo para compatibilidade da API pública.",
        "Ganho: testes criam ClassRegistry() novos e isolados, sem fixtures de limpeza e seguros para paralelismo.",
    ], Inches(0.6), Inches(1.25), Inches(6.3), Inches(5.55), size=13, space=8)
    code_box(slide, "_registry = {}\n\ndef register(classname, cls):\n    module = cls.__module__\n    fullpath = f\"{module}.{classname}\"\n    if classname in _registry and not any(\n        each.__module__ == module\n        for each in _registry[classname]\n    ):\n        _registry[classname].append(cls)\n    elif classname not in _registry:\n        _registry[classname] = [cls]\n    if fullpath not in _registry:\n        _registry.setdefault(fullpath, []).append(cls)\n    else:\n        _registry[fullpath] = [cls]", Inches(7.1), Inches(1.25), Inches(5.7), Inches(2.8), size=8.2, title="ANTES")
    code_box(slide, "class ClassRegistry:\n    def __init__(self) -> None:\n        self._registry = {}\n    def register(self, classname, cls) -> None:\n        ...\n    def get_class(self, classname, *, all=False):\n        ...\n\n_default_registry = ClassRegistry()\n_registry = _default_registry._registry\n\ndef register(classname, cls) -> None:\n    _default_registry.register(classname, cls)", Inches(7.1), Inches(4.18), Inches(5.7), Inches(2.62), size=8.5, title="DEPOIS")


def slide_new_tests():
    slide = new_slide()
    header(slide, "Etapa 7 — Novos testes para OrderedSet", "Etapa 7", 11)
    bullets(slide, [
        "Escolha: maior lacuna de cobertura (65,28 % combinada; 17 linhas e 8 branches) e utilitário relevante para Schema.",
        "OrderedSet é o set_class padrão de Schema, usado em preservação de ordem e em only/exclude; não tinha teste dedicado.",
        "Arquivo novo tests/test_orderedset.py com 12 testes: 10 aprovados e 2 xfail(strict=True) que documentam defeitos.",
        "Cobertura isolada do arquivo subiu de 65,28 % para 91,67 % combinada; restam apenas as linhas 85–89 (__main__).",
        "Suíte completa com os novos testes: 1.205 passed + 2 xfailed (antes: 1.195 passed).",
        "Patch pronto em testes-novos/0001-adiciona-testes-orderedset.patch para PR no projeto original.",
    ], Inches(0.6), Inches(1.3), Inches(6.45), Inches(5.4), size=14, space=10)
    image_fit(slide, FIG / "fig_orderedset_cov.png", Inches(7.25), Inches(1.3), Inches(5.6), Inches(4.15))
    rows = [
        ["Métrica", "Antes", "Depois"],
        ["C0", "68,52 %", "90,74 %"],
        ["C1", "55,56 %", "94,44 %"],
        ["Combinada", "65,28 %", "91,67 %"],
    ]
    table(slide, rows, Inches(7.45), Inches(5.6), Inches(5.2), Inches(1.1), col_widths=[1.6, 1.2, 1.2], font_size=10, header_size=10)


def slide_defects():
    slide = new_slide()
    header(slide, "Etapa 7 — Defeitos documentados em OrderedSet.__eq__", "Etapa 7", 12)
    bullets(slide, [
        "Defeito 1: OrderedSet(['a']) == 42 levanta TypeError por chamar set(42); o contrato espera False/NotImplemented.",
        "Defeito 2: OrderedSet(['a', 'b']) == ['a', 'b'] retorna True, pois set(other) aceita qualquer iterável; listas/strings não são conjuntos.",
        "Cada defeito é evidenciado por um teste xfail(strict=True): a suíte fica verde e falha (XPASS) quando o defeito for corrigido.",
        "Correção sugerida: comparar apenas com collections.abc.Set e retornar NotImplemented para tipos incompatíveis.",
        "Bônus de contribuição externa: patch validado e pronto; PR ainda não aberto por ausência de credenciais no ambiente.",
    ], Inches(0.6), Inches(1.3), Inches(6.55), Inches(5.2), size=14, space=11)
    code_box(slide, "def __eq__(self, other):\n    if isinstance(other, OrderedSet):\n        return (\n            len(self) == len(other)\n            and list(self) == list(other)\n        )\n    return set(self) == set(other)", Inches(7.35), Inches(1.3), Inches(5.5), Inches(1.9), size=9.2, title="orderedset.py · linhas 78–81")
    code_box(slide, "@pytest.mark.xfail(strict=True)\ndef test_eq_non_iterable_returns_false_instead_of_raising(self):\n    assert OrderedSet([\"a\"]) != 42\n\n@pytest.mark.xfail(strict=True)\ndef test_eq_list_is_not_set_equality(self):\n    assert OrderedSet([\"a\", \"b\"]) != [\"a\", \"b\"]", Inches(7.35), Inches(3.4), Inches(5.5), Inches(2.0), size=8.2, title="tests/test_orderedset.py")
    rect(slide, Inches(7.35), Inches(5.65), Inches(5.5), Inches(1.15), LIGHT, line=LIGHT2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text_box(slide, "Resultado: 12 testes adicionados · 10 passed · 2 xfailed", Inches(7.55), Inches(5.8), Inches(5.1), Inches(0.4), size=14, bold=True, color=TEAL)
    text_box(slide, "Defeitos reais revelados apenas ao testar métodos antes descobertos.", Inches(7.55), Inches(6.22), Inches(5.1), Inches(0.45), size=11.5, color=MUTED)


def slide_mutation():
    slide = new_slide()
    header(slide, "Bônus — Teste de mutação com mutmut", "Bônus", 13)
    cards(slide, [
        ("59", "mutantes gerados"),
        ("30 → 59", "mutantes mortos"),
        ("7 → 0", "sobreviventes"),
        ("100 %", "taxa de mutação final"),
    ], Inches(1.08), height=Inches(1.02))
    bullets(slide, [
        "Ferramenta: mutmut 3.10.0, escopo only_mutate = src/marshmallow/orderedset.py.",
        "Antes: 30 mortos, 7 sobreviventes, 22 sem testes (50,8 % do total; 81,1 % dos executados).",
        "Primeira execução após os testes: 2 sobreviventes e 1 timeout revelaram asserções fracas mesmo em linhas cobertas.",
        "Reforços: verificar reversed() após discard, segundo pop() e comparar args exatos de KeyError.",
        "Execução final: 59/59 mutantes mortos, sem sobreviventes, timeouts ou mutantes sem teste.",
        "Lição: cobertura de linhas/branches é condição necessária, mas não suficiente para garantir o oráculo.",
    ], Inches(0.6), Inches(2.45), Inches(6.7), Inches(4.3), size=13.5, space=8)
    image_fit(slide, FIG / "fig_mutacao.png", Inches(7.55), Inches(2.55), Inches(5.25), Inches(4.0))


def slide_conclusions():
    slide = new_slide()
    header(slide, "Conclusões e recomendações", "Síntese", 14)
    bullets(slide, [
        "Suíte madura e rápida: 1.195 testes em 11,44 s, pirâmide 69,4 % unidade / 30,6 % integração / 0 % sistema.",
        "Cobertura alta e concentrada: C0 98,18 %, C1 97,13 %, combinada 97,93 %; 51/63 classes em 100 %.",
        "Hotspot estrutural em Schema: CBO 15, LCOM 204, WMC 151 e CC 24; extrair responsabilidades de _deserialize, _init_fields e _invoke_field_validators.",
        "Testabilidade comprometida pelo registro global class_registry._registry; refatorar para ClassRegistry instanciável e injetável.",
        "Qualidade além da cobertura: FIRST majoritariamente atendido, oráculo fraco em test_render_module e granularidade baixa em testes multicomportamento.",
        "Contribuição efetiva: 12 testes para OrderedSet, cobertura combinada do arquivo de 65,28 % para 91,67 %, 2 defeitos documentados e mutmut 59/59.",
        "Bônus pendente: abrir o PR no repositório marshmallow-code/marshmallow com o patch já pronto.",
    ], Inches(0.6), Inches(1.25), Inches(12.1), Inches(5.45), size=14.5, space=10)


def slide_repro():
    slide = new_slide()
    header(slide, "Reprodutibilidade — scripts e artefatos", "Anexos", 15)
    rows = [
        ["Finalidade", "Comando / fonte", "Artefato"],
        ["Ambiente", ".venv/bin/python scripts/ambiente.py", "analise/ambiente.txt"],
        ["Suíte + cobertura", "pytest --cov=marshmallow --cov-branch ...", "suite.log, resultados.xml, cobertura.xml, coverage.json"],
        ["Pirâmide", "inventario_testes.py && classificar_testes.py", "analise/inventario-testes.csv"],
        ["Cobertura por classe", ".venv/bin/python scripts/cobertura_classes.py", "analise/cobertura-classes.csv"],
        ["Métricas", ".venv/bin/python scripts/metricas_projeto.py", "metricas-classes.csv, metricas-metodos.csv"],
        ["Figuras", "python3 scripts/gerar_figuras.py", "analise/figuras/*.png"],
        ["Relatório PDF", ".venv/bin/python scripts/gerar_relatorio_pdf.py", "relatorio/RELATORIO_FINAL.pdf"],
        ["Slides", ".venv/bin/python scripts/gerar_slides.py", "slides/APRESENTACAO.pptx e .pdf"],
    ]
    table(slide, rows, Inches(0.55), Inches(1.25), Inches(12.25), Inches(4.5), col_widths=[1.9, 5.3, 5.0], font_size=11, header_size=11.5)
    rect(slide, Inches(0.55), Inches(6.0), Inches(12.25), Inches(0.72), LIGHT, line=LIGHT2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text_box(slide, "Versão fixa: marshmallow 4.4.0 · commit 6467453a50008eb489713c61875ba6645646b305 · branch dev", Inches(0.75), Inches(6.16), Inches(11.8), Inches(0.4), size=13, bold=True, color=NAVY)


def build():
    slide_title()
    slide_project()
    slide_suite()
    slide_pyramid()
    slide_coverage()
    slide_gaps()
    slide_metrics()
    slide_hotspots()
    slide_qualitative()
    slide_testability()
    slide_new_tests()
    slide_defects()
    slide_mutation()
    slide_conclusions()
    slide_repro()
    prs.save(PPTX_PATH)
    print("Slides gerados em:", PPTX_PATH)
    office = shutil.which("libreoffice") or shutil.which("soffice")
    if office:
        subprocess.run(
            [office, "--headless", "--convert-to", "pdf", "--outdir", str(OUT_DIR), str(PPTX_PATH)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        pdf = OUT_DIR / "APRESENTACAO.pdf"
        print("PDF dos slides:", pdf if pdf.exists() else "conversão indisponível")


if __name__ == "__main__":
    build()
