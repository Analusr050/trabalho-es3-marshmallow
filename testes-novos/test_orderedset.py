import pytest

from marshmallow.orderedset import OrderedSet


class TestOrderedSet:
    def test_init_preserves_order_and_removes_duplicates(self):
        ordered = OrderedSet("abracadaba")
        assert list(ordered) == ["a", "b", "r", "c", "d"]

    def test_add_appends_new_and_ignores_existing(self):
        ordered = OrderedSet(["a", "b"])
        ordered.add("c")
        ordered.add("a")
        assert list(ordered) == ["a", "b", "c"]

    def test_discard_removes_and_absent_is_noop(self):
        ordered = OrderedSet(["a", "b", "c"])
        ordered.discard("b")
        ordered.discard("missing")
        assert list(ordered) == ["a", "c"]
        assert list(reversed(ordered)) == ["c", "a"]

    def test_reversed(self):
        ordered = OrderedSet(["a", "b", "c"])
        assert list(reversed(ordered)) == ["c", "b", "a"]
        assert list(reversed(OrderedSet())) == []

    def test_pop_last(self):
        ordered = OrderedSet(["a", "b", "c"])
        assert ordered.pop() == "c"
        assert list(ordered) == ["a", "b"]
        assert len(ordered) == 2
        assert ordered.pop() == "b"
        assert list(ordered) == ["a"]

    def test_pop_first(self):
        ordered = OrderedSet(["a", "b", "c"])
        assert ordered.pop(last=False) == "a"
        assert list(ordered) == ["b", "c"]

    def test_pop_empty_raises_key_error(self):
        with pytest.raises(KeyError) as excinfo:
            OrderedSet().pop()
        assert excinfo.value.args == ("set is empty",)

    def test_repr_empty_and_non_empty(self):
        assert repr(OrderedSet()) == "OrderedSet()"
        assert repr(OrderedSet(["a", "b"])) == "OrderedSet(['a', 'b'])"

    def test_eq_orderedset_requires_same_order(self):
        assert OrderedSet(["a", "b"]) == OrderedSet(["a", "b"])
        assert OrderedSet(["a", "b"]) != OrderedSet(["b", "a"])
        assert OrderedSet(["a", "b"]) != OrderedSet(["a"])

    def test_eq_plain_set_is_order_insensitive(self):
        assert OrderedSet(["a", "b"]) == {"b", "a"}
        assert OrderedSet(["a", "b"]) != {"a"}

    # Defeito: __eq__ chama set(other) sem verificar o tipo de `other`.
    # Comparar com um não iterável deveria retornar False (ou NotImplemented),
    # mas propaga TypeError.
    @pytest.mark.xfail(
        strict=True, reason="__eq__ propaga TypeError ao comparar com não iterável"
    )
    def test_eq_non_iterable_returns_false_instead_of_raising(self):
        assert OrderedSet(["a"]) != 42

    # Defeito: listas e strings são convertidas em set, então um OrderedSet
    # pode ser considerado igual a uma lista com os mesmos elementos.
    @pytest.mark.xfail(
        strict=True, reason="__eq__ compara igual a listas/strings, não só a sets"
    )
    def test_eq_list_is_not_set_equality(self):
        assert OrderedSet(["a", "b"]) != ["a", "b"]
