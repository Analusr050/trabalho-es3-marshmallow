# Etapa 2 — Classificação dos testes (pirâmide)

Classificação dos testes do projeto **marshmallow** (`tests/`) em testes de **unidade**,
**integração** e **sistema**.

- **Projeto:** biblioteca Python `marshmallow` 4.4.0 (serialização e desserialização de tipos).
- **Versão fixada:** commit `6467453a50008eb489713c61875ba6645646b305` (branch `dev`, 19 commits
  após a tag `4.4.0`).
- **Ambiente da medição:** Python 3.12.3 · pytest 9.2.0.
- **Artefatos:** `analise/inventario-testes.csv` (653 métodos com nível, casos e justificativa),
  gerado por `scripts/inventario_testes.py` e `scripts/classificar_testes.py`.

## 1. Critérios adotados

O projeto é uma biblioteca pura: não há interface gráfica, banco de dados, rede ou CLI. A
pirâmide é aplicada ao que a biblioteca expõe.

| Nível | Definição aplicada neste projeto |
|---|---|
| **Unidade** | Exercita um único componente de forma isolada: um campo de `fields`, um validador de `validate`, uma função de `utils`, o `ErrorStore`, o registro de classes (`class_registry`), as exceções ou opções de declaração do `Schema`. Usa entradas fixas e tipos simples/in-memory; pode usar um `Schema` mínimo apenas como apoio. |
| **Integração** | Exercita a cooperação entre componentes: `Schema` orquestrando `fields` + `validate` + hooks (`pre_load`, `post_load`, `validates`, `validates_schema`) + `Context`, incluindo fluxos completos de `dump`/`load` e schemas aninhados. |
| **Sistema** | Fluxo ponta a ponta através de uma fronteira externa real (HTTP, banco, CLI, arquivo). O marshmallow não possui essa fronteira; `dumps`/`loads` de JSON rodam em processo e foram classificados como integração. |

A classificação é **por escopo predominante do arquivo/classe de teste**, pois a suíte não usa
marcadores (`@pytest.mark.unit` etc.) nem separação de diretórios por nível. Nos arquivos mistos
a separação foi feita por classe de teste.

## 2. Resumo quantitativo

Há duas unidades de contagem possíveis: **métodos `test_*` escritos** e **casos coletados pelo
pytest** (cada combinação de `@pytest.mark.parametrize` vira um caso). O relatório anterior do
grupo (`RELATORIO_TESTES.md`) usa casos; o inventário por método permite auditar cada teste.

### Por métodos `test_*` (653)

| Nível | Métodos | % |
|---|---:|---:|
| **Unidade** | 371 | 56,8 % |
| **Integração** | 282 | 43,2 % |
| **Sistema** | 0 | 0,0 % |
| **Total** | **653** | **100 %** |

### Por casos coletados/executados (1.195)

| Nível | Casos | % |
|---|---:|---:|
| **Unidade** | 829 | 69,4 % |
| **Integração** | 366 | 30,6 % |
| **Sistema** | 0 | 0,0 % |
| **Total** | **1.195** | **100 %** |

Os números por casos reproduzem exatamente a tabela de `RELATORIO_TESTES.md` (829 / 366 / 0).

**Achado do inventário:** 5 dos 653 métodos `test_*` estão escritos dentro de `class MySchema`
(`tests/test_schema.py:1652`), uma subclasse de `Schema` que **não segue o padrão `Test*`** e
portanto **não é coletada pelo pytest**. Eles aparecem no CSV com `casos = 0` e
justificativa própria; os 648 métodos restantes correspondem aos 1.195 casos executados.

## 3. Classificação por arquivo

### Métodos

| Arquivo | Unidade | Integração | Sistema | Total |
|---|---:|---:|---:|---:|
| `tests/test_context.py` | 0 | 12 | 0 | 12 |
| `tests/test_decorators.py` | 0 | 32 | 0 | 32 |
| `tests/test_deserialization.py` | 108 | 56 | 0 | 164 |
| `tests/test_error_store.py` | 31 | 0 | 0 | 31 |
| `tests/test_exceptions.py` | 7 | 0 | 0 | 7 |
| `tests/test_fields.py` | 56 | 0 | 0 | 56 |
| `tests/test_options.py` | 10 | 0 | 0 | 10 |
| `tests/test_registry.py` | 10 | 0 | 0 | 10 |
| `tests/test_schema.py` | 0 | 176 | 0 | 176 |
| `tests/test_serialization.py` | 71 | 6 | 0 | 77 |
| `tests/test_utils.py` | 13 | 0 | 0 | 13 |
| `tests/test_validate.py` | 65 | 0 | 0 | 65 |
| **Total** | **371** | **282** | **0** | **653** |

### Casos

| Arquivo | Unidade | Integração | Sistema | Total |
|---|---:|---:|---:|---:|
| `tests/test_context.py` | 0 | 12 | 0 | 12 |
| `tests/test_decorators.py` | 0 | 44 | 0 | 44 |
| `tests/test_deserialization.py` | 298 | 101 | 0 | 399 |
| `tests/test_error_store.py` | 31 | 0 | 0 | 31 |
| `tests/test_exceptions.py` | 7 | 0 | 0 | 7 |
| `tests/test_fields.py` | 110 | 0 | 0 | 110 |
| `tests/test_options.py` | 10 | 0 | 0 | 10 |
| `tests/test_registry.py` | 10 | 0 | 0 | 10 |
| `tests/test_schema.py` | 0 | 203 | 0 | 203 |
| `tests/test_serialization.py` | 123 | 6 | 0 | 129 |
| `tests/test_utils.py` | 19 | 0 | 0 | 19 |
| `tests/test_validate.py` | 221 | 0 | 0 | 221 |
| **Total** | **829** | **366** | **0** | **1.195** |

## 4. Classificação detalhada

### 4.1 `tests/test_validate.py` — 65 métodos, 221 casos

| Classes | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| funções de módulo | 65 | 221 | Unidade | Validadores de `validate` (`URL`, `Email`, `Range`, `Length`, `Regexp`, `OneOf`, etc.) testados isoladamente com entradas fixas; sem `Schema`. |

### 4.2 `tests/test_utils.py` — 13 métodos, 19 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| funções de módulo | 13 | 19 | Unidade | Funções utilitárias puras de `utils` (`get_value`, `set_value`, `is_collection`, `from_timestamp`, `missing`). |

### 4.3 `tests/test_exceptions.py` — 7 métodos, 7 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestValidationError` | 7 | 7 | Unidade | Comportamento de `ValidationError` isolado (mensagens e normalização). |

### 4.4 `tests/test_error_store.py` — 31 métodos, 31 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestMergeErrors` (30) + função de módulo (1) | 31 | 31 | Unidade | `ErrorStore` isolado (`merge_errors`, armazenamento e limpeza de erros). |

### 4.5 `tests/test_registry.py` — 10 métodos, 10 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| funções de módulo | 10 | 10 | Unidade | Registro de classes em `class_registry` e resolução de nomes, sem I/O. |

### 4.6 `tests/test_options.py` — 10 métodos, 10 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestFieldOrdering` (5), `TestIncludeOption` (3), `TestManyOption` (2) | 10 | 10 | Unidade | Opções do `Schema` (ordem de campos, `include`, `many`) em schemas mínimos; configuração sem fluxo completo de API. |

### 4.7 `tests/test_fields.py` — 56 métodos, 110 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestAbstractBaseFields` (4) | 4 | 4 | Unidade | Criação e instanciação das classes-base abstratas de `fields`. |
| `TestField` (6), `TestParentAndName` (12), `TestMetadata` (1), `TestErrorMessages` (4), `TestPluckFiekd` (1) | 24 | 50 | Unidade | Campo de `fields` isolado (metadados, parent/name, erros, Pluck). |
| `TestNestedField` (4), `TestListNested` (7), `TestTupleNested` (2), `TestDictNested` (3) | 16 | 41 | Unidade | Campo `Nested`/`List`/`Tuple`/`Dict` isolado; `Schema` mínimo apenas como apoio. |
| `TestFieldPreAndPostLoad` (11) + função de módulo (1) | 12 | 15 | Unidade | Callbacks `pre_load`/`post_load` do campo; `Schema` mínimo como apoio. |

### 4.8 `tests/test_serialization.py` — 77 métodos, 129 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestFieldSerialization` | 71 | 123 | Unidade | Campo isolado de `fields` serializado/desserializado sem orquestração de `Schema`. |
| `TestSchemaSerialization` (2) + funções de módulo (4) | 6 | 6 | Integração | `Schema` real orquestra campos no `dump`/`load`; fluxo de serialização em processo. |

### 4.9 `tests/test_deserialization.py` — 164 métodos, 399 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestDeserializingNone` | 7 | 51 | Unidade | Campo isolado com valor `None` e `allow_none`. |
| `TestFieldDeserialization` | 101 | 247 | Unidade | Campo isolado de `fields` desserializado com entradas fixas e exceções esperadas. |
| `TestSchemaDeserialization` | 40 | 41 | Integração | `Schema` + `fields` no fluxo de `load`. |
| `TestValidation` | 13 | 19 | Integração | `Schema` + validadores + coleta/limpeza de erros. |
| funções de módulo (3) | 3 | 41 | Integração | Fluxos de `load` com erros e validação de entrada inválida. |

### 4.10 `tests/test_schema.py` — 176 métodos, 203 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| 13 classes `Test*` (61) + funções de módulo (110) | 171 | 203 | Integração | `Schema` orquestra `fields`, validadores, hooks, herança e contexto; fluxo completo de `dump`/`load`. |
| `MySchema` | 5 | 0 | Integração (não coletado) | `Schema` + `fields` + handler de erro; métodos `test_*` em classe que não segue `Test*`, portanto não executados pelo pytest. |

### 4.11 `tests/test_decorators.py` — 32 métodos, 44 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestPassOriginal` (2), `TestValidatesDecorator` (7), `TestValidatesSchemaDecorator` (12) + funções de módulo (11) | 32 | 44 | Integração | Hooks/decoradores (`pre_load`, `post_dump`, `validates`, `validates_schema`) atravessam `Schema` e `fields`. |

### 4.12 `tests/test_context.py` — 12 métodos, 12 casos

| Classe | Métodos | Casos | Nível | Justificativa |
|---|---:|---:|---|---|
| `TestContext` | 12 | 12 | Integração | `Context` experimental em cooperação com `Schema`/`fields` durante `load`. |

## 5. Casos de fronteira e decisões

- **`test_fields.py` como unidade:** classes como `TestNestedField` e `TestFieldPreAndPostLoad`
  instanciam um `Schema` mínimo para exercitar o campo. O objeto do teste continua sendo o
  campo; o `Schema` é apenas o meio de acoplá-lo. Por isso permanecem em unidade.
- **`test_options.py` como unidade:** valida opções de configuração (`Meta`, ordenação, `include`,
  `many`) em schemas mínimos, sem o fluxo de API completo.
- **`dumps`/`loads` como integração:** JSON de ponta a ponta em processo não tem fronteira
  externa real; pela definição adotada não é teste de sistema.
- **`test_locales` equivalente inexistente:** não há validação global de catálogo de dados no
  marshmallow; o topo da pirâmide fica vazio.
- **Métodos não coletados:** os 5 métodos em `MySchema` (`tests/test_schema.py:1660-1739`) são
  casos reais de teste de handler de erro, mas o pytest não os coleta porque o nome da classe
  não começa com `Test`. Eles foram mantidos no inventário com `casos = 0` para evidência; mover
  para uma classe `Test*` os incorporaria à suíte (5 casos de integração).
- **`parametrize`:** a contagem por casos infla arquivos com muitas parametrizações unitárias
  (`test_validate.py`: 65 métodos → 221 casos). Por isso a leitura da pirâmide usa as duas
  contagens.

## 6. Leitura da pirâmide

```
        /\
       /--\      Sistema       0  ( 0,0 %)  biblioteca sem fronteira externa
      /    \
     /------\    Integração  366  (30,6 %)  Schema + fields + validação/hooks/contexto
    /        \
   /----------\  Unidade     829  (69,4 %)  campos, validadores, utils, erros, registro
```

- **Por casos (1.195):** 69,4 % / 30,6 % / 0 %. A base é larga e próxima da recomendação
  clássica 70/20/10 de Valente (2020), com o topo concentrado em integração porque o sistema é
  uma biblioteca in-process.
- **Por métodos (653):** 56,8 % / 43,2 % / 0 %. A proporção de integração sobe porque testes de
  `Schema` são pouco parametrizados, enquanto muitos testes unitários de validação são
  fortemente parametrizados.
- **Integração cobre os pontos de acoplamento reais:** `Schema` ↔ `fields`, validadores, hooks e
  `Context`. É onde um defeito de cooperação escaparia dos testes unitários.
- **Sistema = 0 é esperado:** não existe aplicação com UI, rede, banco ou CLI. Um teste de
  sistema exigiria uma fronteira externa; o mais próximo (`json.dumps`/`loads`) continua em
  processo.

### Comparação com 70/20/10

| Visão | Unidade | Integração | Sistema | Leitura |
|---|---:|---:|---:|---|
| Recomendação (Valente) | 70 % | 20 % | 10 % | referência |
| Casos (1.195) | 69,4 % | 30,6 % | 0 % | base aderente; integração acima e sistema ausente pela natureza de biblioteca |
| Métodos (653) | 56,8 % | 43,2 % | 0 % | integração maior por causa dos testes não parametrizados de `Schema` |

## 7. Reprodutibilidade

```bash
cd /home/analu/Downloads/marshmallow/trabalho-es3-marshmallow
.venv/bin/python scripts/inventario_testes.py
.venv/bin/python scripts/classificar_testes.py
```

- `scripts/inventario_testes.py` percorre `tests/test_*.py` com `ast` e conta os casos coletados
  por `pytest --collect-only -q`, gerando `analise/inventario-testes.csv` com `arquivo`, `classe`,
  `metodo`, `linha` e `casos`.
- `scripts/classificar_testes.py` aplica as regras acima, preenche `nivel` e `justificativa` no
  mesmo CSV e imprime o resumo por nível e por arquivo.
- Conferência: 653 métodos (371 unidade, 282 integração, 0 sistema; 5 sem casos coletados) e
  1.195 casos (829 unidade, 366 integração, 0 sistema).
