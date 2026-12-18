# Etapa 4 — Métricas de projeto (LCOM, CBO e complexidade ciclomática)

Métricas estruturais calculadas sobre o código de produção do **marshmallow**
(`src/marshmallow/`, commit `6467453a50008eb489713c61875ba6645646b305`).

- **Projeto:** biblioteca Python `marshmallow` 4.4.0 (serialização/desserialização).
- **Ambiente da medição:** Python 3.14.10 · radon 6.0.1 · 63 classes e 230 métodos/funções executáveis.
- **Artefatos:** `scripts/metricas_projeto.py`, `analise/metricas-classes.csv`,
  `analise/metricas-metodos.csv`, `analise/metricas-resumo.txt`.

## 1. Metodologia

A linguagem Python tem classes, então a unidade adotada é a **classe** definida em
`src/marshmallow/*.py` e, para a complexidade, o **método/função** definido diretamente no corpo da
classe ou no módulo. Módulos sem classes (`utils.py`, `decorators.py`, `class_registry.py`) têm
suas funções medidas na coluna `(módulo)` de `metricas-metodos.csv`; LCOM e CBO só se aplicam a
classes. Declarações `@overload` (assinaturas de tipagem sem corpo executável) foram excluídas,
assim como o critério de exclusão da Etapa 3.

| Métrica | Definição adotada | Implementação |
|---|---|---|
| **LCOM (principal)** | LCOM de Chidamber & Kemerer (LCOM1): para os métodos da classe, `P` = pares que **não** compartilham nenhum atributo de instância (`self.x`) e `Q` = pares que compartilham ao menos um; `LCOM = max(0, P − Q)`. Zero = coesa; valores altos indicam métodos que acessam conjuntos disjuntos de estado. | AST próprio em `scripts/metricas_projeto.py` |
| **LCOM4 (complementar)** | Número de componentes conexos do grafo de métodos, com arestas entre métodos que compartilham atributo de instância ou que chamam outro método via `self`. `1` = coesa; `>1` = responsabilidades separadas. | AST próprio |
| **CBO** | Número de **classes distintas** referenciadas pela classe: bases/herança, anotações de tipo, construtores, `isinstance`/exceções e referências qualificadas por módulo. Exclui a própria classe, builtins, construções de `typing`/`__future__` e símbolos do projeto que não são classes (constantes/funções). Inclui classes do projeto e da stdlib usadas como tipo. | AST próprio com resolução de imports |
| **Complexidade ciclomática (CC)** | Complexidade de McCabe por método/função, calculada pelo `radon.complexity.cc_visit`; `rank` A–F do próprio radon. `WMC` = soma das CC dos métodos da classe. | `radon` 6.0.1 |

**Limitações assumidas:** CBO é uma aproximação estática — chamadas dinâmicas em parâmetros
(`obj.metodo()`) não revelam o tipo do colaborador e não são contadas; atributos de instância são
identificados por `self.atributo`. LCOM considera todos os métodos definidos na classe (incluindo
dunder methods e propriedades), o que penaliza classes com muitos métodos utilitários curtos e sem
estado (`_Missing`) e é sensível a métodos que só delegam. LCOM4 atenua esse efeito ao agrupar
métodos por conectividade.

## 2. Visão geral

| Indicador | Valor |
|---|---:|
| Classes analisadas | 63 |
| Métodos/funções analisados | 230 |
| CC média / máxima | 3,16 / 24 |
| Distribuição de rank (A/B/C/D/E/F) | 200 / 22 / 7 / 1 / 0 / 0 |
| Métodos com CC 1–2 / 3–5 / 6–10 / >10 | 127 / 73 / 22 / 8 |
| Classes com LCOM = 0 (coesas) / LCOM > 0 | 46 / 17 |
| LCOM médio | 5,16 |
| Classes com CBO = 0 / CBO > 0 | 9 / 54 |
| CBO médio / máximo | 2,32 / 15 |
| Maior WMC | 151 (`Schema`), seguido de 45 (`Field`) e 40 (`Mapping`) |

A maior parte do código é simples: **200 de 230** métodos (87 %) têm CC ≤ 5 (rank A) e **46 de 63**
classes têm LCOM = 0. Os valores extremos se concentram em `schema.py` (3 classes, WMC 170, CC
máxima 24) e em `fields.py` (35 classes, WMC 307, CC máxima 18), os dois maiores módulos do
projeto (1.026 e 353 linhas nas classes `Schema` e `Field`).

## 3. Complexidade ciclomática dos métodos

Top 10 métodos por CC (arquivo:linha):

| CC | Rank | Método | Linha |
|---:|:---:|---|---:|
| 24 | D | `schema.py : Schema._deserialize` | 597 |
| 19 | C | `schema.py : Schema._init_fields` | 982 |
| 18 | C | `fields.py : Mapping._deserialize` | 1684 |
| 17 | C | `schema.py : Schema._invoke_field_validators` | 1124 |
| 13 | C | `fields.py : Nested.schema` | 555 |
| 13 | C | `schema.py : Schema._do_load` | 842 |
| 12 | C | `error_store.py : merge_errors` (módulo) | 37 |
| 11 | C | `fields.py : Mapping._serialize` | 1658 |
| 10 | B | `schema.py : SchemaMeta.resolve_hooks` | 158 |
| 10 | B | `schema.py : Schema.__init__` | 408 |

Outros métodos com CC 5–9 incluem `Field.__init__`/`deserialize`/`serialize`, `TimeDelta._deserialize`,
`Enum.__init__`, `Schema._run_validator`, `_invoke_schema_validators`, `_invoke_processors`,
`validate.Range.__call__`, `validate.Length.__call__` e `utils.from_timestamp`.

**Leitura:** o único método rank D é `Schema._deserialize`, que concentra o tratamento de
`unknown`, `many`, `partial`, campos aninhados e coleta de erros — e também é o ponto com mais
branches no relatório de cobertura. Os métodos com CC ≥ 10 são os candidatos naturais a
refatoração por extração de métodos e aos testes de caminho mais difíceis (Etapas 6 e 7).

## 4. LCOM e LCOM4

Classes com LCOM > 0 (17 de 63):

| Arquivo : classe | Métodos | Atributos `self` | LCOM | LCOM4 | WMC |
|---|---:|---:|---:|---:|---:|
| `schema.py : Schema` | 25 | 38 | 204 | 3 | 151 |
| `fields.py : Field` | 14 | 27 | 63 | 2 | 45 |
| `fields.py : Number` | 7 | 6 | 17 | 1 | 13 |
| `constants.py : _Missing` | 5 | 0 | 10 | 5 | 5 |
| `orderedset.py : OrderedSet` | 10 | 4 | 7 | 3 | 20 |
| `schema.py : SchemaMeta` | 4 | 0 | 6 | 4 | 16 |
| `fields.py : Nested` | 7 | 13 | 3 | 1 | 30 |
| `fields.py : UUID` | 3 | 2 | 3 | 2 | 8 |
| `validate.py : Validator` | 3 | 3 | 3 | 2 | 4 |
| `fields.py : Pluck` | 4 | 6 | 2 | 2 | 9 |
| `fields.py : String` | 2 | 1 | 1 | 2 | 5 |
| `fields.py : IP` | 3 | 3 | 1 | 2 | 7 |
| `fields.py : IPInterface` | 3 | 3 | 1 | 2 | 7 |
| `types.py : RenderModule` | 2 | 0 | 1 | 2 | 2 |
| `validate.py : Email` | 3 | 6 | 1 | 1 | 9 |
| `validate.py : ContainsOnly` | 2 | 2 | 1 | 1 | 5 |
| `validate.py : ContainsNoneOf` | 2 | 2 | 1 | 1 | 5 |

**Leitura:**

- **`Schema` (LCOM 204, WMC 151)** é a classe mais problemática pelas duas óticas: 25 métodos, 38
  atributos de instância e métodos que tratam ciclos de vida distintos (`__init__`, `dump`, `load`,
  validação, hooks, `_init_fields`, `from_dict`, etc.). O LCOM4 = 3 mostra que, apesar do volume,
  os métodos formam três grandes agrupamentos conectados; ainda assim, a classe acumula muitas
  responsabilidades (baixa coesão funcional) e é o principal hotspot de complexidade.
- **`Field` (LCOM 63, LCOM4 2)** repete o padrão em menor escala: inicialização/serialização/
  validação de campos, com muitos atributos.
- **`_Missing` (LCOM 10, LCOM4 5)** é um artefato didático da métrica: é um singleton sem estado
  cujos 5 métodos dunder apenas retornam `False`/`self`/repr; não há estado para compartilhar, então
  LCOM1 e LCOM4 ficam altos sem indicar problema real de projeto.
- **`OrderedSet` (LCOM 7, LCOM4 3)** tem métodos de lista ligada (`add`, `discard`, `__iter__`,
  `__reversed__`, `pop`) e métodos auxiliares (`__repr__`, `__eq__`); a estrutura é pequena e usada
  por `Schema.set_class`, mas apresentava a maior lacuna de cobertura (Etapa 3) — o que motivou os
  novos testes da Etapa 7.
- `Number` tem LCOM 17 mas LCOM4 = 1: todos os métodos estão conectados por chamadas/atributos
  compartilhados, porém com atributos usados em subconjuntos diferentes (`num_type`, `as_string`,
  etc.), o que infla o LCOM1.

## 5. CBO (acoplamento entre classes)

Top 10 classes por CBO:

| CBO | LCOM | Arquivo : classe |
|---:|---:|---|
| 15 | 204 | `schema.py : Schema` |
| 7 | 0 | `fields.py : Mapping` |
| 6 | 3 | `fields.py : Nested` |
| 6 | 0 | `fields.py : List` |
| 6 | 0 | `fields.py : Tuple` |
| 5 | 0 | `fields.py : Enum` |
| 4 | 2 | `fields.py : Pluck` |
| 4 | 0 | `fields.py : Decimal` |
| 4 | 1 | `fields.py : IP` |
| 4 | 1 | `fields.py : IPInterface` |

`Schema` referencia **15 classes distintas**: `collections.abc.Mapping`, `collections.abc.Sequence`,
`decimal.Decimal`, `ipaddress.IPv4Address`, `IPv4Interface`, `IPv6Address`, `IPv6Interface`,
`marshmallow.error_store.ErrorStore`, `exceptions.StringNotCollectionError`,
`exceptions.ValidationError`, `fields.Field`, `orderedset.OrderedSet`, `schema.SchemaMeta`,
`schema.SchemaOpts` e `uuid.UUID`. É o único CBO de dois dígitos; as demais classes ficam entre 0 e
7, com média 2,32. Nove classes têm CBO = 0: `_Missing`, `MarshmallowHook`, `ErrorStore`, `MarshmallowError`,
`RegistryError`, `_BaseFieldKwargs`, `SchemaOpts`, `SchemaValidator` e `RenderModule`.

**Leitura:** o acoplamento é moderado e localizado. `Schema` concentra simultaneamente o maior
CBO, o maior LCOM, o maior WMC e a maior CC — é a "classe-deus" da biblioteca. Em contrapartida,
`OrderedSet` tem CBO = 1 (apenas `collections.abc.MutableSet`), sendo fácil de testar isoladamente,
e os validadores de `validate.py` têm CBO entre 1 e 4.

## 6. Síntese e relação com as demais etapas

- **Hotspot estrutural:** `Schema` (CBO 15, LCOM 204, WMC 151, CC máx. 24) e, em segundo plano,
  `Field` (LCOM 63) e `Mapping` (CC 18, CBO 7). A classe `Schema` concentra as maiores lacunas de
  branches defensivos da Etapa 3 (`_deserialize`, `_run_validator`, `_invoke_field_validators`).
- **Código utilitário simples:** `orderedset.py`, `utils.py`, `error_store.py`, `constants.py` e
  `exceptions.py` têm baixa complexidade média; a maior lacuna de cobertura estava justamente em
  `OrderedSet`, que tem CBO 1 e pode ser testada isoladamente — alvo escolhido para a Etapa 7.
- **Acoplamento global fora das métricas de classe:** `class_registry.py` não tem classes (só
  funções de módulo) e por isso não aparece no CBO de classe; seu estado global `_registry` é o
  principal problema de testabilidade do projeto, tratado na Etapa 6.
- **Cobertura vs. métricas:** os 10 métodos mais complexos incluem caminhos ainda não cobertos
  pela suíte base (`Schema._deserialize` linha 699→695, `_invoke_field_validators` 1147–1148,
  `Mapping._serialize` 1676→1675), mostrando que complexidade alta e lacuna de cobertura se
  concentram nos mesmos pontos.

## 7. Reprodutibilidade

```bash
cd trabalho-es3-marshmallow
.venv/bin/python scripts/metricas_projeto.py
```

O script lê `marshmallow/src/marshmallow`, usa `radon` para a complexidade e grava
`analise/metricas-classes.csv` (63 linhas, uma por classe), `analise/metricas-metodos.csv`
(230 linhas, uma por método/função) e imprime o resumo em `analise/metricas-resumo.txt`.
