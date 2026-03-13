import pytest
from tools.calculator_tool import safe_eval


def test_safe_eval_addition():
    assert safe_eval("2+3") == 5


def test_safe_eval_multiplication():
    assert safe_eval("4*5") == 20


def test_safe_eval_complex():
    assert safe_eval("(2+3)*4") == 20


def test_safe_eval_invalid():
    with pytest.raises(ValueError):
        safe_eval("import os")


def test_safe_eval_division_by_zero():
    with pytest.raises(ValueError, match="Division by zero"):
        safe_eval("1/0")


def test_safe_eval_rejects_string_constant():
    with pytest.raises(ValueError):
        safe_eval("'abc'")


def test_safe_eval_rejects_too_long_expression():
    long_expr = "1+" * 300 + "1"
    with pytest.raises(ValueError, match="Expression too long"):
        safe_eval(long_expr)
