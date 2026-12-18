# Etapa 7 — Contribuição: novos testes (e bônus de mutação)

Novos testes escritos para o **marshmallow** (`tests/test_orderedset.py`), no commit fixado
`6467453a50008eb489713c61875ba6645646b305`.

- **Arquivos entregues:** `testes-novos/test_orderedset.py`,
  `testes-novos/0001-adiciona-testes-orderedset.patch` (patch pronto para aplicação/PR) e cópia
  executável em `marshmallow/tests/test_orderedset.py` (clone ignorado pelo git do trabalho).
- **Resultado da suíte com os novos testes:** **1.205 passed, 2 xfailed** em 0,88 s
  (1.195 testes base + 10 novos aprovados + 2 novos `xfail` estritos que documentam defeitos).
- **Artefatos do bônus de mutação:** `analise/mutacao-antes.log`,
  `analise/mutacao-antes-resultados.txt`, `analise/mutacao-antes-cicd.json`,
  `analise/mutacao-depois.log`, `analise/mutacao-depois-resultados.txt`,
  `analise/mutacao-depois-cicd.json`.

## 1. Justificativa da escolha

O alvo escolhido foi a classe utilitária **`OrderedSet`** (`src/marshmallow/orderedset.py`) — na
prática, o conjunto de seus métodos públicos (`__reversed__`, `pop`, `discard`, `__repr__`,
`__eq__`, além de `add`/`__iter__`/`__init__` usados como apoio). A escolha se justifica pelos
números das etapas anteriores:

- **Maior lacuna de cobertura da Etapa 3:** `orderedset.py` tinha C0 68,52 % (17 linhas
  descobertas), C1 55,56 % e cobertura combinada **65,28 %** — sozinho respondia por 17 das 33
  linhas descobertas do projeto (51,5 %) e 8 dos 16 branches. Todas as lacunas estavam em
  `__reversed__` (linhas 60–64), `pop` (67–71), `repr` vazio (75), `__eq__` com `OrderedSet`
  (79–80), `discard` com chave ausente (47→−46), além do bloco `if __name__ == "__main__"`
  (85–89).
- **Relevância funcional:** `OrderedSet` é o `set_class` padrão de `Schema`
  (`src/marshmallow/schema.py:309`) e é usado para preservar a ordem declarada dos campos e em
  `only`/`exclude` de `Schema` e `Nested`; `test_fields.py` chega a declará-lo explicitamente
  (`set_class = OrderedSet`). Apesar disso, não havia arquivo de teste dedicado (`tests/test_orderedset.py`
  não existia) e os métodos `pop` e `__reversed__`, que fazem parte da API pública de um
  `MutableSet`, nunca eram chamados pela suíte.
- **Baixo acoplamento (Etapa 4):** CBO = 1 (apenas `collections.abc.MutableSet`), LCOM 7 /
  LCOM4 3, WMC 20 — fácil de testar isoladamente, sem dublês.
- **Métodos mal cobertos e com defeitos latentes:** a leitura de `__eq__` revelou dois
  comportamentos questionáveis (abaixo), que só aparecem quando se testam os métodos não cobertos.

## 2. Testes adicionados

Arquivo `tests/test_orderedset.py`, seguindo as convenções da suíte (pytest, classe `Test*`,
importação de `marshmallow.orderedset`, sem fixtures globais):

| Método | O que verifica | Asserções |
|---|---|---:|
| `test_init_preserves_order_and_removes_duplicates` | `OrderedSet("abracadaba")` deduplica e preserva ordem de inserção. | 1 |
| `test_add_appends_new_and_ignores_existing` | `add` de chave nova acrescenta ao fim; chave existente não reordena. | 1 |
| `test_discard_removes_and_absent_is_noop` | `discard` remove mantendo `__iter__` e `__reversed__` coerentes (garante o elo `next[1] = prev`); chave ausente não altera. | 2 |
| `test_reversed` | `reversed(OrderedSet)` devolve do último ao primeiro; conjunto vazio devolve iterador vazio. | 2 |
| `test_pop_last` | `pop()` remove e retorna o último, atualiza `len`, e um segundo `pop()` continua funcionando. | 5 |
| `test_pop_first` | `pop(last=False)` remove e retorna o primeiro. | 2 |
| `test_pop_empty_raises_key_error` | `pop()` em conjunto vazio levanta `KeyError` com `args == ("set is empty",)`. | 2 (1 `pytest.raises` + 1 `assert`) |
| `test_repr_empty_and_non_empty` | `repr` vazio é `OrderedSet()` e não vazio é `OrderedSet(['a', 'b'])`. | 2 |
| `test_eq_orderedset_requires_same_order` | Dois `OrderedSet` só são iguais com mesma ordem e mesmos elementos. | 3 |
| `test_eq_plain_set_is_order_insensitive` | Igualdade com `set` comum ignora ordem e respeita conteúdo. | 2 |
| `test_eq_non_iterable_returns_false_instead_of_raising` (`xfail` estrito) | Documenta defeito: comparar com não iterável deveria ser `False`/`NotImplemented`, mas levanta `TypeError`. | 1 |
| `test_eq_list_is_not_set_equality` (`xfail` estrito) | Documenta defeito: `OrderedSet(["a","b"]) == ["a","b"]` retorna `True`, tratando lista como set. | 1 |

Cobertura isolada de `orderedset.py` executando `tests/test_orderedset.py`:

| Métrica | Antes (suíte base, Etapa 3) | Depois (novos testes) |
|---|---:|---:|
| C0 (statements) | 68,52 % (37/54) | **90,74 % (49/54)** |
| C1 (branches) | 55,56 % (10/18) | **94,44 % (17/18)** |
| Combinada | 65,28 % | **91,67 %** |
| Linhas descobertas | 17 | 5 (apenas 85–89, bloco `if __name__ == "__main__"`) |

*(Os números "antes" são o recorte por arquivo da Etapa 3: 54 statements, 18 branches, 17 linhas
descobertas; o CSV por classe/módulo separa `OrderedSet` (16 branches) do código de módulo
(2 branches). Com os novos testes, falta apenas o branch 84→85 de entrada do bloco `__main__`,
que não é executado por import.)*

## 3. Defeitos revelados

Os dois testes marcados `@pytest.mark.xfail(strict=True)` evidenciam defeitos reais em
`OrderedSet.__eq__` (linhas 78–81):

```python
def __eq__(self, other):
    if isinstance(other, OrderedSet):
        return len(self) == len(other) and list(self) == list(other)
    return set(self) == set(other)
```

**Defeito 1 — `TypeError` ao comparar com não iterável.**
`OrderedSet(["a"]) == 42` executa `set(other)` → `set(42)` → `TypeError: 'int' object is not
iterable`. O contrato de `__eq__` em Python espera `NotImplemented`/`False` para tipos
incompatíveis (como `set([1]) == 42` → `False`). Caso que evidencia:
`test_eq_non_iterable_returns_false_instead_of_raising` (xfail estrito).

**Defeito 2 — igualdade com listas/strings.** A conversão `set(other)` em qualquer iterável faz
`OrderedSet(["a", "b"]) == ["a", "b"]` retornar `True` (e `OrderedSet("ab") == "ab"` também),
embora `set(["a", "b"]) == ["a", "b"]` seja `False`. Um `OrderedSet` não deveria se declarar
igual a uma lista/string; o fallback deveria comparar apenas com `collections.abc.Set` (ou
retornar `NotImplemented`). Caso que evidencia: `test_eq_list_is_not_set_equality` (xfail
estrito).

Os testes `xfail` mantêm a suíte verde (os casos falham como esperado) e falham com
`XPASS(strict)` se os defeitos forem corrigidos, forçando a atualização do teste.

## 4. Bônus — Teste de mutação (mutmut)

- **Ferramenta:** `mutmut` 3.10.0, executado no clone do projeto.
- **Escopo:** `source_paths = src/marshmallow`, `only_mutate = src/marshmallow/orderedset.py`.
  Mutantes gerados: **59**.
- **Seleção de testes:** `tests/test_fields.py` e `tests/test_options.py` antes (testes
  existentes que exercitam `OrderedSet` indiretamente via `Schema`); depois, o mesmo conjunto mais
  `tests/test_orderedset.py`. A seleção foi fixada para comparar antes/depois com o mesmo custo;
  a suíte completa em processo novo não foi usada no mutmut porque o estado global de
  `class_registry` (Etapa 6) quebra a reexecução de `test_registry.py`/`test_schema.py` no mesmo
  processo do runner.
- **Fluxo dos testes:** `mutmut run --max-children 4`; resultados exportados com
  `mutmut results` e `mutmut export-cicd-stats`.

| Momento | Mutantes | Mortos | Sobreviveram | Timeout | Sem testes |
|---|---:|---:|---:|---:|---:|
| **Antes** (só testes existentes) | 59 | 30 | 7 | 0 | 22 |
| **Depois** (com `test_orderedset.py`) — 1ª execução | 59 | 56 | 2 | 1 | 0 |
| **Depois** (testes reforçados) — execução final | **59** | **59** | **0** | **0** | **0** |

- **Antes:** 50,8 % dos mutantes mortos (30/59) e, entre os executados, 81,1 % (30/37); 22
  mutantes ficaram sem teste algum, exatamente nas linhas descobertas (`__reversed__`, `pop`,
  `__repr__` vazio, `__eq__`) — mutação e cobertura concordam na direção.
- **Primeira execução depois:** dois mutantes sobreviveram mesmo com as linhas já cobertas:
  1. `discard__mutmut_6`: `next[1] = prev` → `next[1] = None` (quebra o elo para trás). Não era
     detectado porque os testes iteravam apenas para frente após `discard`.
  2. `pop__mutmut_4`: mensagem `raise KeyError("set is empty")` alterada para `"XXset is
     emptyXX"`; o `match="set is empty"` era uma busca por substring e continuava casando.
     Um mutante `discard__mutmut_7` (`next[2] = prev`) causou timeout (laço infinito ao iterar).
  Os testes foram reforçados: `test_discard_removes_and_absent_is_noop` passou a verificar
  `reversed()` após a remoção; `test_pop_last` passou a fazer um segundo `pop()`; e
  `test_pop_empty_raises_key_error` passou a comparar `excinfo.value.args == ("set is empty",)`.
- **Execução final:** **59/59 mortos** (100 %), sem sobreviventes, timeouts ou mutantes sem teste.

**Discussão cobertura × mutação.** A cobertura subiu de 65,28 % para 91,67 % (combinada), mas a
mudança mais informativa veio da mutação: já com os métodos `discard` e `pop` **cobertos** (linhas
executadas), dois mutantes sobreviveram porque as asserções não observavam o elo reverso nem o
conteúdo exato da mensagem de erro. Ou seja, cobertura de linhas/branches é condição necessária
mas não suficiente para garantir o oráculo; os mutantes sobreviventes apontaram exatamente as
asserções fracas, e o reforço delas elevou a taxa de mutação de 50,8 % para 100 % sem ampliar o
número de linhas cobertas (as linhas restantes, 85–89, são apenas o bloco de demonstração
`__main__`, que o mutmut não precisa executar para os mutantes gerados).

## 5. Contribuição externa (bônus)

O patch pronto para contribuição está em
`testes-novos/0001-adiciona-testes-orderedset.patch` (arquivo novo `tests/test_orderedset.py`
aplicável com `git apply`). Ele segue as convenções do projeto (pytest, `tests/test_*.py`,
nomes `test_*`, sem dependências novas) e pode ser enviado como PR ao repositório
`marshmallow-code/marshmallow`. **O PR ainda não foi aberto** porque este ambiente não tem
credenciais/autorização de push no repositório original; o patch e o teste executável ficam
prontos para abertura manual.

## 6. Reprodutibilidade

```bash
cd trabalho-es3-marshmallow
# novos testes (cópia executável no clone)
cd marshmallow
../.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_orderedset.py
../.venv/bin/python -m pytest -q -p no:cacheprovider   # suíte completa: 1205 passed, 2 xfailed

# cobertura isolada do arquivo
../.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_orderedset.py \
    --cov=marshmallow.orderedset --cov-branch --cov-report=term-missing

# mutação (configuração usada; recrie setup.cfg na raiz do clone antes de rodar)
cat > setup.cfg <<'EOF'
[mutmut]
source_paths =
    src/marshmallow
only_mutate =
    src/marshmallow/orderedset.py
pytest_add_cli_args =
    -q
    -p
    no:cacheprovider
pytest_add_cli_args_test_selection =
    tests/test_fields.py
    tests/test_options.py
    tests/test_orderedset.py
EOF
../.venv/bin/mutmut run --max-children 4
../.venv/bin/mutmut results
```
