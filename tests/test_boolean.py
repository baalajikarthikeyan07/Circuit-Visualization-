import pytest
from sympy.logic import simplify_logic

from utils.boolean_parser import minterms_of, parse_expression, truth_table


def test_truth_table_and_minterms():
    expr, vars_ = parse_expression("A & B")
    assert truth_table(expr, vars_) == [((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)]
    assert minterms_of(expr, vars_) == [3]


def test_xor_and_alternative_notation():
    e1, v1 = parse_expression("A ^ B")
    e2, v2 = parse_expression("A XOR B")
    assert minterms_of(e1, v1) == minterms_of(e2, v2) == [1, 2]
    e3, v3 = parse_expression("A' * B + A * B'")
    assert minterms_of(e3, v3) == [1, 2]


def test_simplification():
    expr, _ = parse_expression("A & B | A & ~B")
    assert str(simplify_logic(expr, form="dnf")) == "A"


def test_invalid_input_is_rejected():
    for bad in ["", "A & & ", "A $ B", "hello", "A & B & C & D & E & F & G"]:
        with pytest.raises(ValueError):
            parse_expression(bad)


def test_code_injection_is_blocked():
    for bad in ["__import__('os').system('ls')", "open('x')", "A.__class__"]:
        with pytest.raises(ValueError):
            parse_expression(bad)


def test_textbook_notation_with_brackets_and_primes():
    e, v = parse_expression("(A+B)'")
    assert minterms_of(e, v) == [0]                       # NOR
    e, v = parse_expression("((A+B)'+C)'")
    assert minterms_of(e, v) == [2, 4, 6]
    e, v = parse_expression("A''")
    assert minterms_of(e, v) == [1]
    e, v = parse_expression("A.B + A'.B'")                # XNOR
    assert minterms_of(e, v) == [0, 3]


def test_constants_zero_and_one():
    e, v = parse_expression("A & 1")
    assert minterms_of(e, v) == [1]
    e, v = parse_expression("A | 0")
    assert minterms_of(e, v) == [1]
    e, v = parse_expression("A & 0")
    assert minterms_of(e, v) == []


@pytest.mark.parametrize("bad", ["A'B", "(A+B", "A+B)", "A ' ", "A & 2", "AB"])
def test_more_invalid_inputs(bad):
    with pytest.raises(ValueError):
        parse_expression(bad)
