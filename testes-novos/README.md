# Novos testes (Etapa 7)

- `test_orderedset.py`: 12 métodos de teste para `marshmallow.orderedset.OrderedSet`
  (10 passam; 2 `xfail` estritos documentam defeitos de `__eq__`).
- `0001-adiciona-testes-orderedset.patch`: patch que adiciona `tests/test_orderedset.py` ao
  repositório do marshmallow, pronto para aplicar (`git apply`) e abrir um PR.

A cópia executada durante a análise está em `marshmallow/tests/test_orderedset.py` (o clone é
ignorado pelo git deste trabalho). Justificativa, cobertura, defeitos e resultados do mutmut
estão em `relatorio/CONTRIBUICAO_NOVOS_TESTES.md`.
