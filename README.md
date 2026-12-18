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
| `scripts/metricas_projeto.py` | Calcula LCOM, CBO e complexidade ciclomática (Etapa 4) |
| `analise/metricas-classes.csv`, `analise/metricas-complexidade.csv` | Métricas por classe e por método |
| `relatorio/METRICAS_PROJETO.md` | Relatório da Etapa 4 |
| `relatorio/LEITURA_TESTES.md` | Relatório da Etapa 5 (amostra, FIRST e dublês) |
| `analise/inventario-testes.csv` | 653 métodos com casos, nível e justificativa |
| `analise/cobertura-classes.csv` | 63 classes com C0/C1, lacunas e branches faltantes |
| `relatorio/CLASSIFICACAO_PIRAMIDE_TESTES.md` | Relatório da Etapa 2 (pirâmide de testes) |
| `relatorio/COBERTURA_TESTES.md` | Relatório da Etapa 3 (cobertura C0/C1 e lacunas) |
| `analise/suite.log` | Saída completa da suíte (um teste por linha) |
| `analise/resultados.xml` | Resultados no formato JUnit |
| `analise/cobertura.xml`, `analise/coverage.json`, `analise/.coverage` | Cobertura C0/C1 (Cobertura, JSON e base do coverage.py) |
| `analise/ambiente.txt` | Ambiente de execução e hashes do código medido |
| `testes-novos/` | Novos testes e patch (Etapa 7) |
| `relatorio/` | Relatórios das etapas |
| `slides/` | Apresentação final |

## Ambiente e reprodução

Requisito do projeto: Python ≥ 3.11. A execução registrada em `analise/` usou Python 3.12.3 e
pytest 9.2.0.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ./marshmallow pytest pytest-cov simplejson radon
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

## Relatório de testes atual

O relatório inicial do grupo está em `../RELATORIO_TESTES.md`.
