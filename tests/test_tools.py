import pytest
from tools.cpp_add_tool import safe_eval


def test_safe_eval_addition():
    assert safe_eval("2+3") == 5


def test_safe_eval_multiplication():
    assert safe_eval("4*5") == 20


def test_safe_eval_complex():
    assert safe_eval("(2+3)*4") == 20


def test_safe_eval_invalid():
    with pytest.raises(ValueError):
        safe_eval("import os")
