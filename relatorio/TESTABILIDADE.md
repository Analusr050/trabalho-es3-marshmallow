# Etapa 6 — Testabilidade

Análise de um ponto do código de produção do **marshmallow** difícil de testar de forma isolada e
proposta de refatoração.

- **Trecho escolhido:** `src/marshmallow/class_registry.py` (registro global de `Schema`) e seus
  pontos de uso em `src/marshmallow/schema.py:152-155` (`SchemaMeta.__init__`) e
  `src/marshmallow/fields.py:593` (`Nested.schema`).
- **Versão:** commit `6467453a50008eb489713c61875ba6645646b305`.

## 1. Trecho escolhido (antes)

```python
# src/marshmallow/class_registry.py
_registry = {}  # type: dict[str, list[SchemaType]]


def register(classname: str, cls: SchemaType) -> None:
    module = cls.__module__
    fullpath = f"{module}.{classname}"
    if classname in _registry and not any(
        each.__module__ == module for each in _registry[classname]
    ):
        _registry[classname].append(cls)
    elif classname not in _registry:
        _registry[classname] = [cls]
    if fullpath not in _registry:
        _registry.setdefault(fullpath, []).append(cls)
    else:
        _registry[fullpath] = [cls]


def get_class(classname: str, *, all: bool = False) -> list[SchemaType] | SchemaType:
    try:
        classes = _registry[classname]
    except KeyError as error:
        raise RegistryError(
            f"Class with name {classname!r} was not found. ..."
        ) from error
    if len(classes) > 1:
        if all:
            return _registry[classname]
        raise RegistryError(
            f"Multiple classes with name {classname!r} were found. ..."
        )
    return _registry[classname][0]
```

Uso no código de produção:

```python
# src/marshmallow/schema.py:152-155 (SchemaMeta.__init__)
def __init__(cls, name, bases, attrs):
    super().__init__(name, bases, attrs)
    if name and cls.opts.register:
        class_registry.register(name, cls)
    cls._hooks = cls.resolve_hooks()

# src/marshmallow/fields.py:593 (Nested.schema)
schema_class = class_registry.get_class(nested, all=False)
```

## 2. Diagnóstico

**O que dificulta o teste isolado**

1. **Estado global mutável compartilhado.** `_registry` é um dicionário de módulo criado uma vez
   no import e usado por todas as definições de `Schema` da aplicação e de todos os testes. Não é
   possível criar um registro "limpo" para um teste sem salvar/copiar/restaurar o dicionário global
   em fixtures, nem executar dois cenários com o mesmo nome de classe de forma independente.
2. **Acoplamento oculto via metaclass.** Basta definir `class MySchema(Schema): pass` em qualquer
   teste para inserir duas entradas em `_registry` (nome curto e caminho completo). O teste não
   declara essa dependência; ela acontece como efeito colateral. Os testes de `test_registry.py`
   (~10 métodos) e de `test_schema.py` precisam inspecionar `class_registry._registry` (estado
   privado) e contar entradas (`assert len(class_registry._registry) == reglen + 2`), o que os
   torna sensíveis à ordem e a execuções repetidas no mesmo processo.
3. **Evidência prática na execução do mutmut (Etapa 7):** ao rodar a suíte selecionada duas vezes
   no mesmo processo, o mutmut falhou no "clean test" com:
   - `tests/test_registry.py::test_serializer_class_registry_register_same_classname_different_module`:
     `assert 2 == 1` em `len(result)` — a classe `MyTestRegSchema` de `modA` já estava no registro
     da execução anterior, somando-se à de `modB`;
   - `tests/test_schema.py::test_class_registry_returns_schema_type`:
     `assert SchemaClass is DefinitelyUniqueSchema` — `get_class` devolveu o objeto de classe da
     execução anterior, não o recém-definido.
   Esses testes passam isoladamente e na suíte completa em processo novo, mas quebram quando há
   reexecução/reuso de processo — sintoma direto da falta de isolamento.
4. **Dificuldade de testar os casos de múltiplas classes por nome.** Os cenários de
   `RegistryError` ("class not found", "multiple classes...") dependem do histórico global; testar
   dois cenários independentes exige manipular a chave global ou usar nomes únicos artificiais
   (`modA`, `modB`), e não é possível testar duas instâncias independentes do registro.

**Princípios de projeto envolvidos**

- **Inversão de Dependência / Dependências Explícitas:** `SchemaMeta` e `fields.Nested` dependem
  diretamente de um módulo-estado global (`class_registry`) em vez de receberem uma abstração
  injetada. O registro é uma dependência concreta e escondida, não um colaborador explícito.
- **Encapsulamento / baixa coesão de estado:** o módulo mistura a política de registro (chaves
  curta e qualificada, substituição) com um único estado global; não há uma unidade encapsulada
  (`ClassRegistry`) que possa ser instanciada e testada por contrato.
- **Isolamento de testes (FIRST — Independent):** o estado global quebra a independência entre
  testes, introduz ordem de execução e impede paralelismo seguro.

## 3. Proposta de refatoração

Extrair o estado e as operações para uma classe `ClassRegistry`, mantendo um registro padrão de
módulo para compatibilidade com a API existente (as funções públicas `register`/`get_class` e o
atributo privado `_registry`, usado pelos testes atuais, continuam funcionando como delegação ao
registro padrão). Assim, o código de produção não muda sua API, e testes novos podem criar
instâncias isoladas.

### Depois

```python
# src/marshmallow/class_registry.py
from __future__ import annotations

import typing

from marshmallow.exceptions import RegistryError

if typing.TYPE_CHECKING:
    from marshmallow import Schema

    SchemaType = type[Schema]


class ClassRegistry:
    """Registro de classes Schema, com estado próprio por instância."""

    def __init__(self) -> None:
        self._registry: dict[str, list[SchemaType]] = {}

    def register(self, classname: str, cls: SchemaType) -> None:
        module = cls.__module__
        fullpath = f"{module}.{classname}"
        if classname in self._registry and not any(
            each.__module__ == module for each in self._registry[classname]
        ):
            self._registry[classname].append(cls)
        elif classname not in self._registry:
            self._registry[classname] = [cls]
        if fullpath not in self._registry:
            self._registry.setdefault(fullpath, []).append(cls)
        else:
            self._registry[fullpath] = [cls]

    def get_class(
        self, classname: str, *, all: bool = False
    ) -> list[SchemaType] | SchemaType:
        try:
            classes = self._registry[classname]
        except KeyError as error:
            raise RegistryError(
                f"Class with name {classname!r} was not found. You may need "
                "to import the class."
            ) from error
        if len(classes) > 1:
            if all:
                return self._registry[classname]
            raise RegistryError(
                f"Multiple classes with name {classname!r} "
                "were found. Please use the full, "
                "module-qualified path."
            )
        return self._registry[classname][0]


# Registro padrão: mantém a API de módulo e o acesso histórico a _registry.
_default_registry = ClassRegistry()
_registry = _default_registry._registry  # compatibilidade com testes/consumidores internos


def register(classname: str, cls: SchemaType) -> None:
    _default_registry.register(classname, cls)


@typing.overload
def get_class(classname: str, *, all: typing.Literal[False] = ...) -> SchemaType: ...
...
def get_class(classname: str, *, all: bool = False) -> list[SchemaType] | SchemaType:
    return _default_registry.get_class(classname, all=all)
```

*(As duas assinaturas `@overload` de `get_class` permanecem idênticas às atuais.)*

Opcionalmente, num segundo passo, `SchemaMeta`/`Nested` poderiam receber um `ClassRegistry` via
opção de `Meta` ou injetado em `Schema`, tornando também o lookup de `Nested("Nome")` isolável;
a proposta acima resolve o registro em si sem quebrar compatibilidade.

### Esboço do teste que passa a ser possível

```python
import pytest

from marshmallow import Schema
from marshmallow.class_registry import ClassRegistry
from marshmallow.exceptions import RegistryError


def test_registries_isolados_nao_compartilham_estado():
    registry_a = ClassRegistry()
    registry_b = ClassRegistry()

    class UserSchema(Schema):
        pass

    registry_a.register("UserSchema", UserSchema)

    assert registry_a.get_class("UserSchema") is UserSchema
    with pytest.raises(RegistryError):
        registry_b.get_class("UserSchema")  # instância b não vê o registro de a


def test_nomes_duplicados_em_modulos_diferentes_sao_isolados_por_teste():
    registry = ClassRegistry()
    ClassA = type("DupSchema", (Schema,), {"__module__": "modA"})
    ClassB = type("DupSchema", (Schema,), {"__module__": "modB"})

    registry.register("DupSchema", ClassA)
    registry.register("DupSchema", ClassB)

    with pytest.raises(RegistryError, match="Multiple classes"):
        registry.get_class("DupSchema")
    assert registry.get_class("DupSchema", all=True) == [ClassA, ClassB]
    assert registry.get_class("modA.DupSchema") is ClassA
    assert registry.get_class("modB.DupSchema") is ClassB
```

Antes da refatoração, os mesmos cenários exigiriam salvar/restaurar `class_registry._registry`
(ou depender de ordem de importação) e nomes de classe únicos por teste; depois, cada teste usa um
`ClassRegistry()` novo, sem fixture de limpeza, sem poluição global e seguro para paralelismo e
reexecução no mesmo processo.
