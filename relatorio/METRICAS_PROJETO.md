# Etapa 4 — Métricas de projeto

LCOM, CBO e complexidade ciclomática do código de produção em `src/marshmallow/`.

- **Projeto:** biblioteca Python `marshmallow` 4.4.0.
- **Versão fixada:** commit `6467453a50008eb489713c61875ba6645646b305` (branch `dev`).
- **Ambiente:** Python 3.12.3.
- **Artefatos:** `analise/metricas-classes.csv` e `analise/metricas-complexidade.csv`, gerados por
  `scripts/metricas_projeto.py`.

### Como foi medido

Escopo: `src/marshmallow`. Python tem classes, então a unidade é a classe; funções de módulo entram apenas na complexidade ciclomática.

- **LCOM1** (Chidamber e Kemerer): max(P − Q, 0), onde P são os pares de métodos sem atributo de instância em comum e Q os pares com algum.
- **LCOM4** (Hitz e Montazeri): número de grupos de métodos ligados por atributo comum ou chamada. 1 indica classe coesa.
- Nos dois LCOM ficam de fora `__init__`, métodos estáticos, de classe e `overload`. Com menos de dois métodos, o valor não se aplica (—).
- **CBO**: número de classes distintas do projeto em Ce ∪ Ca (usadas pela classe ou que a usam), contando herança, corpo e anotações de tipo. Biblioteca padrão não conta.
- **Complexidade ciclomática**: calculada com `radon` 6.0.1. Cada função começa em 1 e soma um ponto
  por `if`, laço, `except`, `assert`, compreensão (e cada filtro dela) e operador `and`/`or`
  adicional; `else` de laço e de `try` também somam. Funções internas não são listadas nem somadas
  à função externa. Outras ferramentas usam outras convenções: o `mccabe`, que ignora, por exemplo,
  `and`/`or`, dá 15 para `Schema._deserialize`, em vez de 24.

Reprodução, na raiz do repositório e com o clone em `marshmallow/`: `pip install radon==6.0.1` e
`python scripts/metricas_projeto.py`.

São 65 classes: todas as definições `class`, incluindo as aninhadas `Schema.Meta` e
`URL.RegexMemoizer`. O CSV da Etapa 3 (`cobertura-classes.csv`) tem 63 linhas porque usa outro
recorte: inclui linhas de módulo e omite classes sem comandos mensuráveis.

**Limitações:** a análise é estática, e um `self.x` herdado conta como atributo, o que pode fazer a classe parecer mais coesa. Acoplamentos dinâmicos (registro de classes por nome, lambdas resolvidas em execução) podem ficar subestimados.

### Complexidade ciclomática

São 239 funções e métodos, com média 3,09, mediana 2 e máximo 24.

| Faixa de CC | Quantidade |
|---|---|
| 1 a 5 | 209 |
| 6 a 10 | 22 |
| 11 a 20 | 7 |
| acima de 20 | 1 |

Métodos com CC ≥ 10 (a lista completa está em `analise/metricas-complexidade.csv`):

| Método/função | CC |
|---|---|
| `schema.Schema._deserialize` | 24 |
| `schema.Schema._init_fields` | 19 |
| `fields.Mapping._deserialize` | 18 |
| `schema.Schema._invoke_field_validators` | 17 |
| `fields.Nested.schema` | 13 |
| `schema.Schema._do_load` | 13 |
| `error_store.merge_errors` | 12 |
| `fields.Mapping._serialize` | 11 |
| `schema.SchemaMeta.resolve_hooks` | 10 |
| `schema.Schema.__init__` | 10 |

### Interpretação

- A maior parte do código é simples: cerca de 87% das funções têm CC até 5.
- `Schema` concentra o risco: CBO 27, o maior do projeto, e vários dos métodos mais complexos, com `_deserialize` (24) à frente.
- `Schema` tem LCOM1 = 169, mas LCOM4 = 1. O LCOM1 cresce com o número de métodos (22); o LCOM4 mostra que eles estão todos conectados. Não há, portanto, uma divisão óbvia da classe só pela coesão.
- `Field` (CBO 22) e `ValidationError` (CBO 19) têm CBO alto principalmente por serem muito usadas (Ca), o que é esperado em uma classe base e na exceção central.
- `constants._Missing` tem LCOM4 = 5 porque seus métodos especiais não usam estado. É um efeito da métrica, não um problema de projeto.

### LCOM e CBO por classe (65 classes)

| Classe | Métodos (LCOM) | LCOM1 | LCOM4 | Ce | Ca | CBO |
|---|---|---|---|---|---|---|
| `constants._Missing` | 5 | 10 | 5 | 0 | 0 | 0 |
| `decorators.MarshmallowHook` | 0 | — | — | 0 | 0 | 0 |
| `error_store.ErrorStore` | 1 | — | — | 0 | 1 | 1 |
| `exceptions.MarshmallowError` | 0 | — | — | 0 | 3 | 3 |
| `exceptions.ValidationError` | 2 | 0 | 1 | 1 | 18 | 19 |
| `exceptions.RegistryError` | 0 | — | — | 0 | 0 | 0 |
| `exceptions.StringNotCollectionError` | 0 | — | — | 1 | 2 | 3 |
| `exceptions._FieldInstanceResolutionError` | 0 | — | — | 1 | 4 | 5 |
| `experimental.context.Context` | 2 | 0 | 1 | 0 | 0 | 0 |
| `fields._BaseFieldKwargs` | 0 | — | — | 0 | 22 | 22 |
| `fields.Field` | 12 | 54 | 3 | 3 | 20 | 22 |
| `fields.Raw` | 0 | — | — | 1 | 2 | 3 |
| `fields.Nested` | 6 | 9 | 1 | 6 | 3 | 9 |
| `fields.Pluck` | 3 | 1 | 1 | 4 | 0 | 4 |
| `fields.List` | 3 | 0 | 1 | 6 | 0 | 6 |
| `fields.Tuple` | 3 | 0 | 1 | 6 | 0 | 6 |
| `fields.String` | 2 | 1 | 2 | 1 | 4 | 5 |
| `fields.UUID` | 3 | 3 | 2 | 1 | 1 | 2 |
| `fields.Number` | 6 | 15 | 1 | 2 | 3 | 5 |
| `fields.Integer` | 1 | — | — | 2 | 1 | 3 |
| `fields.Float` | 1 | — | — | 2 | 1 | 3 |
| `fields.Decimal` | 3 | 1 | 2 | 2 | 1 | 3 |
| `fields.Boolean` | 1 | — | — | 2 | 1 | 3 |
| `fields._TemporalField` | 3 | 0 | 1 | 2 | 3 | 5 |
| `fields.DateTime` | 0 | — | — | 1 | 3 | 4 |
| `fields.NaiveDateTime` | 1 | — | — | 2 | 0 | 2 |
| `fields.AwareDateTime` | 1 | — | — | 2 | 0 | 2 |
| `fields.Time` | 0 | — | — | 1 | 1 | 2 |
| `fields.Date` | 0 | — | — | 1 | 1 | 2 |
| `fields.TimeDelta` | 2 | 0 | 1 | 2 | 1 | 3 |
| `fields.Mapping` | 4 | 0 | 1 | 5 | 1 | 6 |
| `fields.Dict` | 0 | — | — | 1 | 0 | 1 |
| `fields.Url` | 0 | — | — | 3 | 0 | 3 |
| `fields.Email` | 0 | — | — | 3 | 0 | 3 |
| `fields.IP` | 2 | 1 | 2 | 2 | 2 | 4 |
| `fields.IPv4` | 0 | — | — | 1 | 1 | 2 |
| `fields.IPv6` | 0 | — | — | 1 | 1 | 2 |
| `fields.IPInterface` | 2 | 1 | 2 | 2 | 2 | 4 |
| `fields.IPv4Interface` | 0 | — | — | 1 | 1 | 2 |
| `fields.IPv6Interface` | 0 | — | — | 1 | 1 | 2 |
| `fields.Enum` | 2 | 0 | 1 | 5 | 0 | 5 |
| `fields.Method` | 3 | 0 | 1 | 2 | 0 | 2 |
| `fields.Function` | 2 | 1 | 2 | 2 | 0 | 2 |
| `fields.Constant` | 3 | 1 | 2 | 2 | 0 | 2 |
| `orderedset.OrderedSet` | 9 | 12 | 3 | 0 | 1 | 1 |
| `schema.SchemaMeta` | 2 | 1 | 2 | 1 | 3 | 4 |
| `schema.SchemaOpts` | 0 | — | — | 0 | 1 | 1 |
| `schema.Schema` | 22 | 169 | 1 | 23 | 5 | 27 |
| `schema.Schema.Meta` | 0 | — | — | 1 | 0 | 1 |
| `types.SchemaValidator` | 1 | — | — | 0 | 1 | 1 |
| `types.RenderModule` | 2 | 1 | 2 | 0 | 0 | 0 |
| `validate.Validator` | 3 | 3 | 2 | 0 | 10 | 10 |
| `validate.And` | 2 | 0 | 1 | 2 | 1 | 3 |
| `validate.URL` | 3 | 1 | 1 | 3 | 1 | 4 |
| `validate.URL.RegexMemoizer` | 2 | 1 | 1 | 0 | 1 | 1 |
| `validate.Email` | 2 | 1 | 1 | 2 | 1 | 3 |
| `validate.Range` | 3 | 0 | 1 | 2 | 0 | 2 |
| `validate.Length` | 3 | 0 | 1 | 2 | 1 | 3 |
| `validate.Equal` | 3 | 0 | 1 | 2 | 0 | 2 |
| `validate.Regexp` | 3 | 0 | 1 | 2 | 0 | 2 |
| `validate.Predicate` | 3 | 0 | 1 | 2 | 0 | 2 |
| `validate.NoneOf` | 3 | 1 | 1 | 2 | 1 | 3 |
| `validate.OneOf` | 4 | 0 | 1 | 2 | 1 | 3 |
| `validate.ContainsOnly` | 2 | 1 | 1 | 2 | 0 | 2 |
| `validate.ContainsNoneOf` | 2 | 1 | 1 | 2 | 0 | 2 |
