# Raio-X do Projeto Marshmallow — Trabalho Prático de Testes

Análise de testes da biblioteca Python [`marshmallow`](https://github.com/marshmallow-code/marshmallow)
(serialização e desserialização de tipos complexos) para o trabalho prático da disciplina ES3.

## Versão fixada

Todo o trabalho é feito sobre o commit
`6467453a50008eb489713c61875ba6645646b305` (branch `dev`, 19 commits após a tag `4.4.0`,
versão declarada `4.4.0` no `pyproject.toml`). A cópia do código-fonte em `marshmallow/` está
nesse commit e os números do relatório valem para ele.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `marshmallow/` | Código-fonte do Marshmallow no commit fixado |
| `scripts/ambiente.py` | Registra interpretador, commit, pacotes e SHA-256 dos arquivos analisados |
| `scripts/inventario_testes.py` | Inventaria os métodos `test_*` via AST e conta os casos coletados pelo pytest |
| `scripts/classificar_testes.py` | Preenche nível (unidade/integração/sistema) e justificativa de cada teste |
| `scripts/cobertura_classes.py` | Gera a cobertura C0/C1 por arquivo/classe a partir de `analise/coverage.json` |
| `scripts/metricas_projeto.py` | Calcula LCOM, LCOM4, CBO e complexidade ciclomática (radon) das classes/métodos |
| `scripts/gerar_figuras.py` | Gera os gráficos da análise em `analise/figuras/` |
| `scripts/gerar_relatorio_pdf.py` | Gera o relatório final consolidado em PDF com ReportLab |
| `scripts/gerar_slides.py` | Gera a apresentação em `.pptx` e converte para `.pdf` |
| `analise/inventario-testes.csv` | 653 métodos com casos, nível e justificativa |
| `analise/cobertura-classes.csv` | 63 classes com C0/C1, lacunas e branches faltantes |
| `analise/metricas-classes.csv` | 63 classes com LCOM, LCOM4, CBO, WMC e CC máxima/média |
| `analise/metricas-metodos.csv` | 230 métodos/funções com complexidade ciclomática e rank |
| `relatorio/CLASSIFICACAO_PIRAMIDE_TESTES.md` | Relatório da Etapa 2 (pirâmide de testes) |
| `relatorio/COBERTURA_TESTES.md` | Relatório da Etapa 3 (cobertura C0/C1 e lacunas) |
| `relatorio/METRICAS_PROJETO.md` | Relatório da Etapa 4 (LCOM, CBO e complexidade ciclomática) |
| `relatorio/LEITURA_QUALITATIVA_TESTES.md` | Relatório da Etapa 5 (amostra de 20 testes, FIRST e dublês) |
| `relatorio/TESTABILIDADE.md` | Relatório da Etapa 6 (testabilidade e proposta de refatoração) |
| `relatorio/CONTRIBUICAO_NOVOS_TESTES.md` | Relatório da Etapa 7 (novos testes, defeitos e mutação) |
| `analise/mutacao-*.log`, `analise/mutacao-*-cicd.json` | Evidências do teste de mutação antes/depois (mutmut) |
| `analise/suite.log` | Saída completa da suíte (um teste por linha) |
| `analise/resultados.xml` | Resultados no formato JUnit |
| `analise/cobertura.xml`, `analise/coverage.json`, `analise/.coverage` | Cobertura C0/C1 (Cobertura, JSON e base do coverage.py) |
| `analise/ambiente.txt` | Ambiente de execução e hashes do código medido |
| `testes-novos/` | Novos testes (`test_orderedset.py`) e patch para PR (Etapa 7) |
| `relatorio/` | Relatórios das etapas e relatório final consolidado em PDF |
| `relatorio/RELATORIO_FINAL.pdf` | Relatório final consolidado (16 páginas, Etapas 1 a 7) |
| `slides/APRESENTACAO.pptx`, `slides/APRESENTACAO.pdf` | Apresentação final dos resultados |

## Ambiente e reprodução

Requisito do projeto: Python ≥ 3.11. A execução registrada em `analise/` usou Python 3.12.3 e
pytest 9.2.0.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ./marshmallow pytest pytest-cov simplejson radon reportlab python-pptx Pillow
.venv/bin/python scripts/ambiente.py
.venv/bin/python scripts/metricas_projeto.py
```

Suíte com cobertura (gera os relatórios em `analise/`, sem sujar o clone):

```bash
cd marshmallow
COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \
    -p no:cacheprovider --cov=marshmallow --cov-branch \
    --cov-report=term-missing \
    --cov-report=xml:../analise/cobertura.xml \
    --cov-report=json:../analise/coverage.json \
    -o junit_family=legacy --junitxml=../analise/resultados.xml 2>&1 \
    | tee ../analise/suite.log
```

Resultado obtido: **1.195 passed**, C0 98,18 % (1.778/1.811 comandos), C1 97,13 %
(542/558 branches), cobertura combinada 97,93 %.

Etapas 4 e 7 (métricas e novos testes):

```bash
.venv/bin/python scripts/metricas_projeto.py
.venv/bin/python -m pytest -q -p no:cacheprovider marshmallow/tests/test_orderedset.py
```

Com os novos testes: **1.205 passed, 2 xfailed**; mutmut 3.10.0 matou 59/59 mutantes de
`orderedset.py` (antes: 30 mortos, 7 sobreviventes, 22 sem testes). Detalhes e comandos de
reprodução em `relatorio/CONTRIBUICAO_NOVOS_TESTES.md`.

Relatório final consolidado e apresentação (o PDF dos slides requer LibreOffice):

```bash
python3 scripts/gerar_figuras.py
.venv/bin/python scripts/gerar_relatorio_pdf.py
.venv/bin/python scripts/gerar_slides.py
```

Saídas: `relatorio/RELATORIO_FINAL.pdf`, `slides/APRESENTACAO.pptx` e `slides/APRESENTACAO.pdf`.

## Relatório de testes atual

O relatório inicial do grupo está em `../RELATORIO_TESTES.md`.
