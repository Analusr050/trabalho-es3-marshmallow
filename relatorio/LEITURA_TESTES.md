# Etapa 5 — Leitura qualitativa dos testes

Leitura de 18 métodos de teste, com análise FIRST e classificação dos dublês (Meszaros).

- **Projeto:** biblioteca Python `marshmallow` 4.4.0.
- **Versão fixada:** commit `6467453a50008eb489713c61875ba6645646b305` (branch `dev`).
- **Ambiente:** Python 3.12.3.

### Critério da amostra

São 18 métodos de teste, escolhidos intencionalmente (não é amostra aleatória) para:

1. exercitar os pontos de maior complexidade da Etapa 4 (conferido com cobertura por teste: a amostra executa 9 dos 10 métodos com CC ≥ 10; fica de fora `Mapping._serialize`);
2. incluir os dublês encontrados;
3. variar os arquivos de teste, o estilo (curtos, longos, parametrizados) e o nível: pela
   classificação da Etapa 2, são 6 testes de unidade e 12 de integração.

### O que cada teste verifica

Contagem estática: instruções `assert` e blocos `pytest.raises` no corpo do teste, incluindo classes e hooks definidos dentro dele. Em testes parametrizados, a contagem é do código, não das execuções.

| # | Teste (arquivo `tests/test_*.py`) | Nível (Etapa 2) | O que verifica | `assert` | `raises` | Total |
|---|---|---|---|---|---|---|
| 1 | `test_oversized_timestamp_field_deserialization` (deserialization) | unidade | Um timestamp que estoura em `fromtimestamp` (`OverflowError` ou `OSError`) vira `ValidationError`. 4 casos parametrizados. | 0 | 1 | 1 |
| 2 | `test_dict_field_deserialization` (deserialization) | unidade | `Dict` devolve uma cópia do mapeamento e rejeita uma string. | 3 | 1 | 4 |
| 3 | `test_unknown_fields_deserialization` (deserialization) | integração | Políticas `EXCLUDE`, `INCLUDE` e `RAISE`, a precedência do argumento de `load` e os índices com `many`. | 18 | 3 | 21 |
| 4 | `test_deeply_nested_partial_load` (deserialization) | integração | `partial=True` vale em três níveis de aninhamento; sem ele, o erro aparece em `b.c.x`. | 5 | 1 | 6 |
| 5 | `test_load_many_stores_error_indices` (schema) | integração | Com `many=True`, os erros são indexados pela posição do item inválido. | 4 | 1 | 5 |
| 6 | `test_render_module` (schema) | integração | `dumps` usa o `render_module` definido em `Meta`. | 1 | 0 | 1 |
| 7 | `test_nested_lambda` (schema) | integração | `Nested` com lambda resolve schemas recursivos em `load` e `dump`, respeitando `only` e `dump_only`. | 2 | 0 | 2 |
| 8 | `test_invalid_only_and_exclude_with_fields` (schema) | integração | Nomes inexistentes em `only`/`exclude` geram `ValueError` que cita cada um. | 3 | 1 | 4 |
| 9 | `test_invalid_type_passed_to_nested_field` (schema) | integração | Tipo inválido em `Nested` (com e sem `many`) gera a mensagem correta. | 3 | 2 | 5 |
| 10 | `test_predicate` (validate) | unidade | `Predicate` aceita métodos com retorno verdadeiro e rejeita os falsos, repassando argumentos. | 5 | 5 | 10 |
| 11 | `test_predicate_custom_message` (validate) | unidade | A mensagem de erro interpola `{input}` e `{method}`. | 0 | 1 | 1 |
| 12 | `test_validates_decorator` (decorators) | integração | `@validates` em `validate` e `load`, com um item e com `many`, incluindo `valid_data`. | 17 | 2 | 19 |
| 13 | `test_multiple_validators_merge_dict_errors` (decorators) | integração | Erros em dicionário de três `@validates_schema` são mesclados. | 1 | 1 | 2 |
| 14 | `test_skip_on_field_errors` (decorators) | integração | `skip_on_field_errors=True` só executa o validador de schema sem erros de campo. | 11 | 0 | 11 |
| 15 | `test_load_processors_receive_unknown` (decorators) | integração | Os hooks recebem o `unknown` vindo de `Meta`, do `__init__` ou de `load`. 6 casos. | 3 | 0 | 3 |
| 16 | `test_validates_schema_with_context` (context) | integração | `@validates_schema` lê o valor de `Context`. | 1 | 1 | 2 |
| 17 | `test_merging_dict_and_dict` (error_store) | unidade | `merge_errors` une chaves e transforma em lista as repetidas. | 1 | 0 | 1 |
| 18 | `test_deep_merging_dicts` (error_store) | unidade | A mesclagem é recursiva em dicionários aninhados. | 1 | 0 | 1 |

### Princípios FIRST

- **F (rápido):** os 26 casos da amostra rodaram em 0,13 s.
- **I (independente) e R (repetível):** a suíte completa passou 5 vezes em ordem aleatória (`pytest-randomly`), e não há rede nem banco na amostra.
- **S:** todos têm resultado automático de passa/falha; as ressalvas estão na tabela.
- **T:** avaliado pelo commit que introduziu o teste (`git log -S`). “Sim” significa que o código de produção mudou no mesmo commit. Isso é um indício, não prova de que o teste foi escrito antes. “Sem indício”
significa que o commit só alterou testes, o que não permite concluir se o teste foi ou não oportuno.

| # | F | I | R | S (auto-verificável) e observações | T (oportuno) |
|---|---|---|---|---|---|
| 1 | ✔ | ✔ | ✔ | ✔ (patch desfeito pelo `with`) | Sim: mesmo commit da correção (2e0a4fcc, 2023) |
| 2 | ✔ | ✔ | ✔ | ✔ | Sim (244e7760, 2015) |
| 3 | ✔ | ✔ | ✔ | ✔; muitos cenários em um só teste | Sim (05a42384, 2017) |
| 4 | ✔ | ✔ | ✔ | ✔ | Sim (78cdcb83, 2018) |
| 5 | ✔ | ✔ | ✔ | ✔ | Sim (7cba4748, 2015) |
| 6 | ✔ | ✔ | ✔ | ✔ | Sim (3331f832, 2017) |
| 7 | ✔ | ✔ | ✔ | ✔ | Sim (31b784fc, 2019) |
| 8 | ✔ | ✔ | ✔ | ✔ | Sem indício: commit só de testes (84e9a843) |
| 9 | ✔ | ✔ | ✔ | ✔; o primeiro `load` válido não tem asserção explícita | Sim (cf582d14, 2015) |
| 10 | ✔ | ✔ | ✔ | ✔; muitos casos, caberia `parametrize` | Sem indício: commit só de testes (56c2cf5e) |
| 11 | ✔ | ✔ | ✔ | ✔ | Sim (4cb15521, 2015) |
| 12 | ✔ | ✔ | ✔ | ✔; teste longo com vários comportamentos | Sem indício: commit só de testes (28c7e20f) |
| 13 | ✔ | ✔ | ✔ | ✔ | Sem indício: commit só de testes (e32e2221) |
| 14 | ✔ | ✔ | ✔ | ✔; uma asserção fica dentro do hook | Sim (d295dbb6, 2015) |
| 15 | ✔ | ✔ | ✔ | Parcial: as asserções ficam só nos hooks; se não rodarem, o teste passa | Sim (356e21b9, 2025) |
| 16 | ✔ | ✔ | ✔ | ✔ (o `with` restaura o contexto) | Sem indício: commit só de testes (c6c4e889) |
| 17 | ✔ | ✔ | ✔ | ✔ | Sim (b2e5a7da, 2018) |
| 18 | ✔ | ✔ | ✔ | ✔ | Sim (b2e5a7da, 2018) |

**Observação sobre o teste 15:** o `if usage_location == "init"` deveria provavelmente ser `elif`. No caso `"meta"`, o `else` também executa e faz um `load` a mais. O teste continua passando, mas o cenário não fica isolado. Nele são 6 asserções executadas, contra 3 nos casos `"init"` e `"load"`.

### Dublês de teste (Meszaros)

| Dublê | Teste | Classificação | Justificativa pelo uso |
|---|---|---|---|
| `MockDateTimeOSError` e `MockDateTimeOverflowError`, aplicados com `patch("datetime.datetime", ...)` | 1 | **Stub** (sabotador) | Força uma exceção como entrada indireta. O teste não verifica se nem como foi chamado. Apesar do nome “Mock”, não é um mock. |
| `mockjson` (`tests/base.py`) | 6 | **Stub** | `dumps` devolve sempre o mesmo valor, sem serializar nada. A verificação é sobre o retorno, não sobre a chamada. Por não ter implementação funcional, não é fake. |
| Classe local `Dummy` | 10 | **Stub** | Seus métodos devolvem valores controlados que decidem o resultado do `Predicate`. Apesar do nome, não é um dummy, porque é realmente usada. |
| Classe local `Dummy` | 11 | **Stub** | `_false` e `__str__` fornecem valores que aparecem no comportamento verificado. |

Na amostra não há **mocks** (nenhuma verificação de chamadas), **fakes** nem **dummies** no sentido de Meszaros. Os schemas declarados dentro dos testes e o `UserSchema` são código sob teste ou dados de apoio, não dublês.

### Dependências externas

A biblioteca trabalha em memória, e a amostra usa objetos e dicionários reais. A dependência relevante é o comportamento de `datetime.fromtimestamp`, que varia conforme a plataforma. No Linux usado aqui, o valor do teste 1 já gera erro sem o patch (via `OSError`), mas os stubs garantem que os dois caminhos de exceção sejam testados em qualquer sistema.
