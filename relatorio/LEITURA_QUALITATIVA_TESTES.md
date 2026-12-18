# Etapa 5 — Leitura qualitativa dos testes

Leitura de uma amostra de **20 métodos de teste** da suíte do **marshmallow**
(`tests/`, commit `6467453a50008eb489713c61875ba6645646b305`).

- **Projeto:** biblioteca Python `marshmallow` 4.4.0.
- **Ambiente:** Python 3.14.10 · pytest 9.2.0 · suíte completa com 1.195 casos na versão base
  (1.207 com os 12 casos novos da Etapa 7).
- **Fonte dos métodos/linhas:** `analise/inventario-testes.csv` (653 métodos `test_*`).

## 1. Critério de escolha da amostra

A amostra tem 20 métodos (≈3 % dos 653 métodos) e foi escolhida por **amostragem estratificada
intencional**, com os seguintes critérios:

1. **Cobertura de todos os 12 arquivos de teste** (pelo menos um método de cada).
2. **Proporcionalidade entre níveis:** 14 métodos de unidade e 6 de integração (70 % / 30 %),
   próximos à proporção da suíte por casos (69,4 % / 30,6 %, Etapa 2).
3. **Diversidade de forma:** testes parametrizados e não parametrizados, testes de caminho feliz e
   de exceção (`pytest.raises`), testes com fixtures (`user`, `serialized_user`) e testes que
   definem classes auxiliares localmente.
4. **Inclusão deliberada dos casos com dublês:** os dois únicos métodos da suíte que substituem
   dependências (`test_render_module`, com `mockjson`, e
   `test_oversized_timestamp_field_deserialization`, com `patch("datetime.datetime", ...)`).
5. **Contraste de complexidade:** testes com uma asserção, testes com várias asserções e um teste
   com asserções dentro de callbacks (`test_decorated_processors`).

A contagem de asserções considera `assert` no corpo do teste e contextos `pytest.raises` (cada um
conta como uma verificação); asserções dentro de callbacks são contadas separadamente e anotadas.

## 2. Quadro da amostra

Legenda FIRST: **F** Fast · **I** Isolated/Independent · **R** Repeatable · **S** Self-validating ·
**T** Timely. `✓` = atende; `⚠` = atende parcialmente (motivo na seção 3).

| # | Teste (arquivo:linha) | Nível | O que verifica | Asserções | FIRST | Dublê |
|---:|---|---|---|---:|---|---|
| 1 | `test_fields.py:17` `test_field_aliases` (4 casos) | Unidade | Que os aliases `Int/Str/Bool/URL` são o mesmo objeto que `Integer/String/Boolean/Url`. | 1 por caso | F✓ I✓ R✓ S✓ T✓ | Não |
| 2 | `test_fields.py:73` `TestField.test_error_raised_if_missing_is_set_on_required_field` | Unidade | Que `Raw(required=True, load_default=42)` levanta `ValueError` com mensagem específica. | 1 (`pytest.raises`) | F✓ I✓ R✓ S✓ T✓ | Não |
| 3 | `test_deserialization.py:51` `TestDeserializingNone.test_fields_allow_none_deserialize_to_none` (23 casos) | Unidade | Que todo campo de `ALL_FIELDS` com `allow_none=True` desserializa `None` para `None`. | 1 por caso | F✓ I✓ R✓ S✓ T✓ | Não |
| 4 | `test_deserialization.py:86` `TestFieldDeserialization.test_float_field_deserialization` | Unidade | Que `Float.deserialize` aceita `"12.3"` e `12.3` (com `math.isclose`). | 2 | F✓ I✓ R✓ S✓ T✓ | Não |
| 5 | `test_deserialization.py:99` `TestFieldDeserialization.test_integer_field_deserialization` | Unidade | Que `Integer.deserialize` aceita `"42"` e rejeita `"42.0"`, `"bad"` e `{}` com a mensagem `"Not a valid integer."`. | 7 (1 `assert` + 3 `pytest.raises` + 3 `assert`) | F✓ I✓ R✓ S✓ T✓ | Não |
| 6 | `test_validate.py:39` `test_url_absolute_valid` (24 casos) | Unidade | Que `validate.URL(relative=False)` aceita URLs absolutas válidas e devolve o valor. | 1 por caso | F✓ I✓ R✓ S✓ T✓ | Não |
| 7 | `test_utils.py:37` `test_get_value_from_object` (4 casos) | Unidade | Que `utils.get_value` lê atributos/chaves `x` e `y` de NamedTuple, objeto, subclasse de dict e dict. | 2 por caso | F✓ I✓ R✓ S✓ T✓ | Não |
| 8 | `test_utils.py:72` `test_set_value` | Unidade | Que `utils.set_value` cria chaves simples/aninhadas e levanta `ValueError` ao atravessar um valor não-dict. | 4 (3 `assert` + 1 `pytest.raises`) | F✓ I✓ R✓ S✓ T✓ | Não |
| 9 | `test_error_store.py:45` `TestMergeErrors.test_merging_string_and_string` | Unidade | Que `merge_errors("error1", "error2")` combina duas strings em lista. | 1 | F✓ I✓ R✓ S✓ T✓ | Não |
| 10 | `test_exceptions.py:24` `TestValidationError.test_str` | Unidade | Que `str(ValidationError("invalid email"))` é a mensagem, com ou sem `field_name`. | 2 | F✓ I✓ R✓ S✓ T✓ | Não |
| 11 | `test_options.py:21` `TestFieldOrdering.test_declared_field_order_is_maintained_on_dump` | Unidade | Que `dump(user)` mantém a ordem declarada dos campos do `UserSchema`. | 1 | F✓ I✓ R✓ S✓ T✓ | Não (usa fixture `user`) |
| 12 | `test_registry.py:7` `test_serializer_has_class_registry` | Unidade | Que `Schema` registra o nome curto e o caminho completo da classe em `class_registry._registry`. | 4 | F✓ I⚠ R⚠ S✓ T✓ | Não |
| 13 | `test_serialization.py:44` `TestFieldSerialization.test_function_field_passed_func` | Unidade | Que `fields.Function` serializa usando a função recebida. | 1 | F✓ I✓ R✓ S✓ T✓ | Não (usa fixture local `user`) |
| 14 | `test_schema.py:44` `test_serializing_basic_object` | Integração | Que `UserSchema().dump(user)` produz `name`, `age` (float próximo de 42.3) e `registered` verdadeiro. | 3 | F✓ I✓ R✓ S✓ T✓ | Não (usa fixture `user`) |
| 15 | `test_schema.py:75` `test_load_validation_error_stores_input_data_and_valid_data` | Integração | Que, ao falhar a validação, `ValidationError` preserva `data` bruto, mantém `valid_data` com o campo válido desserializado e omite o inválido. | 5 | F✓ I✓ R✓ S✓ T✓ | Não (validador local é colaborador de teste) |
| 16 | `test_schema.py:612` `test_render_module` | Integração | Que `Schema.dumps` usa o módulo definido em `Meta.render_module`, retornando o resultado do módulo. | 1 | F✓ I✓ R✓ S⚠ T✓ | **Stub** (`mockjson`) |
| 17 | `test_decorators.py:133` `TestPassOriginal.test_pass_original_single` | Integração | Que `post_load`/`post_dump` com `pass_original=True` recebem o dado original e anexam `_post_load`/`_post_dump`. | 4 | F✓ I✓ R✓ S✓ T✓ | Não |
| 18 | `test_context.py:31` `TestContext.test_context_load_dump` | Integração | Que um campo customizado lê `Context.get()` em `load`/`dump` e aplica o fator do contexto, dentro e fora de `with Context(...)`. | 4 | F✓ I✓ R✓ S✓ T✓ | Não (campo customizado é colaborador real) |
| 19 | `test_deserialization.py:615` `TestFieldDeserialization.test_oversized_timestamp_field_deserialization` (4 casos) | Unidade | Que `DateTime(format="timestamp"/"timestamp_ms")` converte `OverflowError`/`OSError` de `datetime.fromtimestamp` em `ValidationError("Not a valid datetime.")`. | 1 por caso (`pytest.raises`) | F✓ I✓ R⚠ S✓ T✓ | **Stub/saboteur** (`MockDateTimeOverflowError`, `MockDateTimeOSError` via `patch`) |
| 20 | `test_decorators.py:22` `test_decorated_processors` (2 casos) | Integração | Que todos os hooks (`pre/post_dump`, `pre/post_load`) recebem os argumentos esperados (`many`, `partial`) e que `dump`/`load` preservam o dado nos fluxos simples e `many`. | 4 no corpo + 7 `assert` dentro de callbacks (executados por item/caminho) | F✓ I✓ R✓ S✓ T⚠ | Não |

## 3. Leitura dos princípios FIRST

### Fast (rápida)

Atende em todos os 20 métodos: a suíte completa (1.207 casos com os testes novos) roda em menos
de 1 s neste ambiente, e os testes individuais são na casa de milissegundos. Não há rede, disco,
banco ou espera; a parametrização de URLs/valores apenas repete chamadas em memória.

### Isolated / Independent (isolada)

- **Atende na maioria:** cada teste constrói seus próprios campos/schemas/objetos; os fixtures
  `user`/`serialized_user` são funções fixture (recriados por teste) e testes parametrizados são
  independentes entre casos.
- **Ressalvas relevantes:**
  - **#12 (`test_serializer_has_class_registry`)**: verifica diretamente o dicionário global
    `class_registry._registry` e **não limpa** o estado que cria; depende de o registro global
    conter as classes definidas no próprio teste e seria afetado por ordem/repetição. Além disso,
    todas as classes `MySchema`, `MySubSchema` etc. definidas no arquivo ficam no registro global
    durante o resto da sessão. Na execução do mutmut (Etapa 7), reexecutar `test_registry.py` no
    mesmo processo fez esse teste falhar com `assert len(result) == 2` — evidência concreta da
    fragilidade de isolamento.
  - **#20 e #17**: definem classes `Schema` locais dentro do teste; o metaclass `SchemaMeta` as
    registra no `class_registry` global, deixando resíduo entre execuções (não quebra esses dois
    testes porque eles não fazem lookup por nome, mas quebra a reprodutibilidade em processos
    reaproveitados, como também apareceu no mutmut com `test_class_registry_returns_schema_type`).
  - **#11**: cria `UserSchema()` e chama `dump(user)`, mas a fixture `user` é local ao módulo de
    fixtures e não compartilha estado mutável; atende.
- Em conjunto, a suíte **não é totalmente isolada do estado global do `class_registry`**, mesmo
  que a maioria dos testes se comporte como unidade independente.

### Repeatable (repetível)

- Atende na maioria: entradas fixas, sem números aleatórios (exceto `random.seed(1)` no topo de
  `test_schema.py`), sem rede, sem relógio externo.
- **#19** depende de `datetime.datetime` no fuso local apenas para `fromtimestamp`? O teste força
  `OverflowError`/`OSError` antes de qualquer conversão, então é determinístico; ainda assim usa
  `patch("datetime.datetime")`, que é uma substituição global de módulo — se outro teste usasse
  `datetime` concorrentemente (execução paralela), poderia haver interferência. Por isso `R⚠` na
  tabela (repetível em execução sequencial; cuidado em paralelo).
- **#15** usa `dt.datetime.now(dt.UTC).isoformat()` como entrada, mas o valor é gerado e consumido
  no mesmo teste e só se verifica o tipo `datetime` em `valid_data`; não há dependência de data
  específica. É repetível.
- **#12** (`R⚠`) porque o resultado observado depende do histórico de classes registradas na
  sessão, não só da entrada do teste.

### Self-validating (auto-verificável)

- Todos usam `assert` e/ou `pytest.raises` com mensagem esperada; nenhum depende de inspeção
  manual ou de log.
- **#16 (`test_render_module`)** é auto-verificável, mas o **oráculo é fraco**: `mockjson.dumps`
  ignora o argumento e devolve sempre `b"{'foo': 42}"`; a asserção
  `result == mockjson.dumps("val")` só confirma que `Schema.dumps` delegou ao módulo configurado,
  não que o objeto `User("Joe")` foi serializado corretamente. O teste é válido para o contrato
  "usa `Meta.render_module`", mas não valida conteúdo.
- **#5** concentra sete verificações no mesmo método; todas falham de forma independente e
  autoexplicativa, mas um erro no primeiro caminho impede a execução dos demais (custo de
  diagnóstico maior do que separar os casos).

### Timely (oportuno / rastreável)

- Os testes ficam ao lado do código (`tests/`), seguem nomenclatura `test_*` e foram escritos para
  os componentes correspondentes; vários carregam referências a issues/PRs
  (`#111`, `#1357`, `#1808`, `#347`, `#62`, `#2102`), o que dá rastreabilidade à motivação.
- **#20 (`test_decorated_processors`)** é o exemplo menos "timely" em granularidade: um único
  método parametrizado testa simultaneamente seis hooks, `pass_collection`, `many` e `partial`, com
  asserções dentro dos callbacks. É um teste de contrato amplo e frágil a mudanças de assinatura;
  falhas tendem a apontar para o callback errado só pela mensagem do `assert`. Em compensação,
  cobre de forma integrada o mecanismo de decoradores.

## 4. Dublês de teste (taxonomia de Meszaros)

A busca na suíte (`grep` por `Mock`, `MagicMock`, `patch`, `fake`, `stub`, `sentinel`)
mostra que **somente dois mecanismos de dublê** são usados no projeto:

| Dublê | Onde | Classificação (Meszaros) | Justificativa baseada no uso |
|---|---|---|---|
| `mockjson` (`tests/base.py:283`) | `tests/test_schema.py:612` (`test_render_module`) | **Stub** | Substitui o módulo de renderização (`simplejson`/`json`) em `Meta.render_module`. Seus métodos `dumps`/`loads` devolvem respostas enlatadas e **ignoram o argumento** (`dumps` sempre retorna `b"{'foo': 42}"`). O teste não verifica chamadas nem argumentos (não é *mock*) e o objeto não implementa um comportamento funcional mínimo dependente da entrada (mais próximo de um *stub* do que de um *fake*). |
| `MockDateTimeOSError` / `MockDateTimeOverflowError` (`tests/test_deserialization.py:35-45`) injetados com `unittest.mock.patch("datetime.datetime", ...)` | `tests/test_deserialization.py:615` (`test_oversized_timestamp_field_deserialization`) | **Stub** (variante *saboteur*) | São subclasses de `datetime.datetime` que sobrescrevem `fromtimestamp` para **lançar** `OSError`/`OverflowError`. Servem apenas para forçar o caminho de erro determinístico do campo; não há expectativas nem verificação de interações (não é *mock*), e não são *fake* porque não implementam a operação real de forma simplificada — apenas sabotam o comportamento real. O `patch` garante que o código de produção use o dublê em vez do `datetime` real. |

**Nenhum `mock` ou `dummy` propriamente dito** foi encontrado na suíte (não há
`MagicMock`, `verify`, `assert_called_*`). Os demais objetos usados nos testes não são dublês na
acepção de Meszaros: `validator`/`predicate`/lambdas configurados nos campos são **colaboradores
reais** do teste (validadores que o código de produção deve executar), e `ContextField` em
`test_context_load_dump` é uma **subclasse real** de `fields.Integer` que estende o comportamento
para observar o contexto — não substitui uma dependência externa.

**Como a suíte lida com dependências externas:** o núcleo do marshmallow não tem I/O, rede ou
banco; a única dependência de serialização JSON nos testes é o `simplejson` real (usado em
`tests/base.py` via `UserSchema.Meta.render_module`, exercitando a integração de verdade no
restante da suíte). O `datetime` é usado real em todos os testes de data, exceto no caso
específico de simulação de erro acima, em que é substituído por stub + `patch`. O dublê
`mockjson` é usado só para provar o ponto de extensão `Meta.render_module` sem depender do
formato de saída de um módulo JSON real.

## 5. Conclusões da leitura

- A suíte é majoritariamente **rápida, repetível e auto-verificável**, com muitos testes pequenos
  e parametrizados, coerente com a base de unidade da pirâmide da Etapa 2.
- Os principais pontos fracos qualitativos são: **(a)** dependência de estado global do
  `class_registry` em alguns testes (isolamento parcial), **(b)** testes que acumulam muitos
  cenários/asserções num só método (#5, #20), **(c)** oráculo fraco em `test_render_module` e
  **(d)** uso pontual de `patch` global em `datetime`, aceitável sequencialmente mas sensível a
  paralelismo.
- O uso de dublês é enxuto e consciente: **dois stubs** (um para o módulo de renderização, dois
  stubs de exceção para `datetime`), sem mocks de interação; o restante da suíte prefere objetos
  reais e pequenos, o que é coerente com uma biblioteca pura em memória.
