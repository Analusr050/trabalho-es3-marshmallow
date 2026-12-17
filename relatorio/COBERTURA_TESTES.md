# Etapa 3 — Cobertura de testes (C0/C1)

Análise da cobertura de comandos (**C0**) e de branches (**C1**) da suíte de testes do projeto
**marshmallow** sobre o código-fonte em `src/marshmallow/`.

- **Projeto:** biblioteca Python `marshmallow` 4.4.0 (serialização e desserialização de tipos).
- **Versão fixada:** commit `6467453a50008eb489713c61875ba6645646b305` (branch `dev`, 19 commits
  após a tag `4.4.0`).
- **Ambiente da medição:** Python 3.12.3 · pytest 9.2.0 · pytest-cov 7.1.0 · coverage 7.18.0.
- **Artefatos:** `analise/coverage.json`, `analise/cobertura.xml`, `analise/.coverage`,
  `analise/suite.log`, `analise/resultados.xml` e `analise/cobertura-classes.csv` (63 classes,
  gerado por `scripts/cobertura_classes.py`).

## 1. Metodologia

| Métrica | Definição | Fonte |
|---|---|---|
| **C0 (statements)** | Percentual de comandos executados: `cobertos / statements`. | `coverage.py` com `--cov-branch` |
| **C1 (branches)** | Percentual de arcos de decisão exercitados: `branches_cobertos / branches`. | `coverage.py` com `--cov-branch` |
| **Cobertura combinada** | `(linhas_cobertas + branches_cobertos) / (statements + branches)`. | `coverage.py` (`percent_covered`) |

- A suíte foi executada com `pytest --cov=marshmallow --cov-branch` sobre o pacote instalado em
  modo editável (`pip install -e ./marshmallow`), sem alterar o clone do projeto.
- **1.195 testes passaram** em 11,44 s, sem falhas ou testes pulados.
- **89 linhas excluídas** do denominador pelo `coverage.py`: blocos `if typing.TYPE_CHECKING:`
  (importações só de tipagem), assinaturas `@typing.overload` e métodos abstratos/protocolos
  com corpo `...` (stubs sem execução). Elas não são código executável em tempo de execução e não
  entram no cálculo.
- Cobertura de **funções** não foi usada como métrica principal; o recorte é por **arquivo** e por
  **classe** (`analise/cobertura-classes.csv`). Em arquivos sem classes, o código de módulo
  aparece na linha `(módulo)` do CSV.

## 2. Resultado geral

| Métrica | Coberto | Total | Percentual |
|---|---:|---:|---:|
| **C0 — statements** | 1.778 | 1.811 | **98,18 %** |
| **C1 — branches** | 542 | 558 | **97,13 %** |
| **Combinada** | 2.320 | 2.369 | **97,93 %** |
| Linhas não cobertas | 33 | — | — |
| Branches não cobertos | 16 | — | — |
| Branches parciais | 12 | — | — |
| Linhas excluídas | 89 | — | — |

- **10 dos 14 arquivos** têm C0 = 100 % (9 com statements; `experimental/__init__.py` não tem
  statements) e **9 arquivos** têm C0 e C1 = 100 %.
- **51 das 63 classes** (incluindo módulos) têm C0 = 100 % e C1 = 100 %.
- Toda a lacuna está concentrada em **5 arquivos**: `fields.py`, `orderedset.py`, `schema.py`,
  `decorators.py` e `validate.py`.
- A diferença entre C0 (98,18 %) e C1 (97,13 %) vem de **16 arcos de decisão** não exercitados e
  **12 branches parciais**; vários deles são guardas defensivas ou ramos de compatibilidade.

## 3. Cobertura por arquivo

| Arquivo | C0 | C1 | Combinada | Linhas descobertas | Branches não cobertos |
|---|---:|---:|---:|---:|---:|
| `src/marshmallow/__init__.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/class_registry.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/constants.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/decorators.py` | 100,00 % | 75,00 % | 97,44 % | 0 | 1 |
| `src/marshmallow/error_store.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/exceptions.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/experimental/__init__.py` | — | — | 100,00 % | 0 | 0 |
| `src/marshmallow/experimental/context.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/fields.py` | 98,62 % | 98,39 % | 98,57 % | 11 | 4 |
| `src/marshmallow/orderedset.py` | 68,52 % | 55,56 % | 65,28 % | 17 | 8 |
| `src/marshmallow/schema.py` | 99,07 % | 98,05 % | 98,81 % | 4 | 3 |
| `src/marshmallow/types.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/utils.py` | 100,00 % | 100,00 % | 100,00 % | 0 | 0 |
| `src/marshmallow/validate.py` | 99,63 % | 100,00 % | 99,70 % | 1 | 0 |
| **Total** | **98,18 %** | **97,13 %** | **97,93 %** | **33** | **16** |

`experimental/__init__.py` não tem statements (arquivo só de reexportação); o `coverage.py` o
reporta como 100 %.

## 4. Cobertura por classe

Das 63 linhas do CSV (classes mais código de módulo), **12 apresentam alguma lacuna**. As demais
51 estão com C0 e C1 em 100 %. A tabela abaixo lista as 12 com lacuna:

| Arquivo : classe | Statements | C0 | Branches | C1 | Combinada | Linhas descobertas | Branches faltantes |
|---|---:|---:|---:|---:|---:|---|---|
| `decorators.py : (módulo)` | 35 | 100,00 % | 4 | 75,00 % | 97,44 % | — | 251→254 |
| `fields.py : Constant` | 10 | 90,00 % | 4 | 75,00 % | 85,71 % | 2135 | 2134→2135 |
| `fields.py : Email` | 5 | 80,00 % | 2 | 50,00 % | 71,43 % | 1798 | 1797→1798 |
| `fields.py : Enum` | 34 | 94,12 % | 14 | 100,00 % | 95,83 % | 1962; 1963 | — |
| `fields.py : Mapping` | 71 | 94,37 % | 48 | 97,92 % | 95,80 % | 1627; 1628; 1637; 1638 | 1676→1675 |
| `fields.py : String` | 9 | 77,78 % | 4 | 100,00 % | 84,62 % | 906; 907 | — |
| `fields.py : Url` | 8 | 87,50 % | 2 | 50,00 % | 80,00 % | 1773 | 1772→1773 |
| `orderedset.py : (módulo)` | 18 | 72,22 % | 2 | 50,00 % | 70,00 % | 85; 86; 87; 88; 89 | 84→85 |
| `orderedset.py : OrderedSet` | 36 | 66,67 % | 16 | 56,25 % | 63,46 % | 60–64; 67–71; 75; 80 | 47→−46; 62→−59; 62→63; 67→68; 67→69; 74→75; 79→80 |
| `schema.py : Schema` | 268 | 98,88 % | 134 | 98,51 % | 98,76 % | 804; 1147; 1148 | 699→695; 803→804 |
| `schema.py : SchemaMeta` | 33 | 96,97 % | 10 | 90,00 % | 95,35 % | 183 | 172→183 |
| `validate.py : And` | 15 | 93,33 % | 6 | 100,00 % | 95,24 % | 69 | — |

No CSV, `branches_descobertos` é a contagem de branches não cobertos e `branches_faltantes`
traz os pares `origem→destino`; `branches_parciais` registra decisões em que só um sentido foi
exercitado.

## 5. Lacunas detalhadas

### 5.1 `src/marshmallow/orderedset.py` — 17 linhas, 8 branches (65,28 %)

É a maior lacuna do projeto. `OrderedSet` é um utilitário interno (lista ligada + dicionário)
usado indiretamente por `Schema`; não tem arquivo de teste dedicado.

| Linhas | Elemento | O que não é exercitado |
|---|---|---|
| 60–64 | `OrderedSet.__reversed__` | Iteração reversa nunca é chamada pela suíte. |
| 67–71 | `OrderedSet.pop` | `pop()` (com `last=True` ou `False`) e o erro de conjunto vazio não são testados. |
| 75 | `OrderedSet.__repr__` | Ramo de `repr` de conjunto vazio. |
| 80 | `OrderedSet.__eq__` | Comparação entre dois `OrderedSet` (só a comparação com `set` comum é exercitada). |
| 85–89 | bloco `if __name__ == "__main__"` | Código de demonstração executado apenas se o arquivo for rodado como script; nunca roda em import. |

Branches não cobertos: `discard` com chave ausente (47→−46), saída do laço de `__reversed__`
(62→−59), laço de `pop` (67→68/69), `repr` vazio (74→75), `__eq__` com `OrderedSet` (79→80) e
entrada do `__main__` (84→85).

### 5.2 `src/marshmallow/fields.py` — 11 linhas, 4 branches (98,57 %)

Todas as lacunas são caminhos de erro/validação de configuração raros:

| Linha(s) | Classe / método | Caminho não exercitado |
|---|---|---|
| 906–907 | `String._deserialize` | `bytes` com UTF-8 inválido → `ValidationError("invalid_utf8")`. |
| 1627–1628, 1637–1638 | `Mapping.__init__` | `keys`/`values` que não são `Field` → `_FieldInstanceResolutionError` convertido em `ValueError`. |
| 1676→1675 | `Mapping._serialize` | Chave que não está em `keys` quando `value_field is None` (ramo `k not in keys`). |
| 1773, 1772→1773 | `Url.__init__` | Guarda que exige `error_messages["invalid"]` do tipo `str` (erro de configuração do usuário). |
| 1798, 1797→1798 | `Email.__init__` | Mesma guarda de mensagem de erro não textual. |
| 1962–1963 | `Enum.__init__` | `by_value` inválido → `ValueError` de resolução de campo. |
| 2135, 2134→2135 | `Constant._validate_missing` | Guarda defensiva `None` com `allow_none=False`; o comentário no código a chama de "paranoid check". |

### 5.3 `src/marshmallow/schema.py` — 4 linhas, 3 branches (98,81 %)

| Linha(s) | Classe / método | Caminho não exercitado |
|---|---|---|
| 183, 172→183 | `SchemaMeta.resolve_hooks` | Ramo `else` do `for ... else` marcado no próprio código como inalcançável ("We should never hit this"). |
| 699→695 | `Schema._deserialize` | Laço de chaves desconhecidas com `unknown` diferente de `INCLUDE`/`RAISE`; o código não valida `unknown`, então só ocorre com valor fora das constantes suportadas. |
| 804, 803→804 | `Schema._run_validator` | `ValidationError` de campo que está em `declared_fields` mas não em `fields` (fallback de campo declarado não carregado). |
| 1147–1148 | `Schema._invoke_field_validators` | Em `many=True` com `@validates(campo)`, item da lista sem o campo validado (`KeyError` ignorado). |

### 5.4 `src/marshmallow/validate.py` — 1 linha, 0 branches (99,70 %)

- Linha 69 (`And._repr_args`): a representação textual de `And` não é exercitada; o validador em si
  tem C1 = 100 %.

### 5.5 `src/marshmallow/decorators.py` — 0 linhas, 1 branch (97,44 %)

- Branch 251→254 (`set_hook`): ramo falso de `if hook_config is not None:`. Na prática
  `hook_config` é sempre um `defaultdict(list)`; o ramo cobre um estado defensivo em que o
  atributo `__marshmallow_hook__` seja explicitamente `None`.

## 6. Leitura qualitativa

- **Cobertura alta e concentrada:** 98,18 % de C0 e 97,13 % de C1 são bons indicadores para uma
  biblioteca com 1.811 comandos; 9 dos 13 arquivos com statements estão em 100 % de C0.
- **`orderedset.py` distorce o agregado:** sozinho responde por 17 das 33 linhas descobertas
  (51,5 %) e 8 dos 16 branches. Como é um utilitário interno sem teste dedicado, é o alvo mais
  direto para a Etapa 7 (testes de `__reversed__`, `pop`, `__eq__`, `discard` e `repr`).
- **`fields.py` tem volume, mas pouca variedade de lacuna:** as 11 linhas são essencialmente
  validações de erro de tipo/configuração (`invalid_utf8`, `keys`/`values` inválidos,
  `Enum(by_value=...)`, guards de `error_messages`).
- **Ramos defensivos em `schema.py`:** dois dos três branches não cobertos são comentados no
  código como inalcançáveis/paranóicos ou dependem de estado interno incomum. Cobri-los exige
  testes diretos de métodos privados ou validação de entrada, o que é um trade-off para a Etapa 6.
- **C1 < C0 é esperado:** branches exigem exercitar os dois sentidos de cada decisão; os 12
  branches parciais estão listados em `analise/cobertura-classes.csv` para orientar testes de
  exceção e caminhos alternativos.
- **Sem exclusões abusivas:** as 89 linhas excluídas são `TYPE_CHECKING`, `@overload` e stubs
  abstratos/protocolos (`...`), sem `# pragma: no cover` no código-fonte. O percentual, portanto,
  não é maquiado por supressões.

## 7. Reprodutibilidade

```bash
cd /home/analu/Downloads/marshmallow/trabalho-es3-marshmallow
cd marshmallow
COVERAGE_FILE=../analise/.coverage ../.venv/bin/python -m pytest -v \
    -p no:cacheprovider --cov=marshmallow --cov-branch \
    --cov-report=term-missing \
    --cov-report=xml:../analise/cobertura.xml \
    --cov-report=json:../analise/coverage.json \
    -o junit_family=legacy --junitxml=../analise/resultados.xml 2>&1 \
    | tee ../analise/suite.log
cd ..
.venv/bin/python scripts/cobertura_classes.py
```

- `scripts/cobertura_classes.py` lê `analise/coverage.json` e grava
  `analise/cobertura-classes.csv` com `arquivo`, `classe`, `statements`, cobertos, descobertos,
  C0, branches, cobertos, parciais, descobertos, C1, cobertura combinada, linhas descobertas e
  branches faltantes; também imprime o resumo por arquivo e o total no terminal.
- Conferência: 33 linhas descobertas e 16 branches não cobertos, somando 49 lacunas; 63 classes
  no CSV; 51 delas com C0 e C1 em 100 %.
