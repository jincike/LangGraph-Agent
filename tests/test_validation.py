import pytest

from tools.validation import INT32_MAX, coerce_int32, require_non_empty_text


def test_coerce_int32_accepts_int_like_values():
    assert coerce_int32(12, field_name="a") == 12
    assert coerce_int32(12.0, field_name="a") == 12
    assert coerce_int32("12", field_name="a") == 12
    assert coerce_int32("  12  ", field_name="a") == 12


def test_coerce_int32_rejects_invalid_values():
    with pytest.raises(ValueError):
        coerce_int32(True, field_name="a")
    with pytest.raises(ValueError):
        coerce_int32(12.5, field_name="a")
    with pytest.raises(ValueError):
        coerce_int32("", field_name="a")
    with pytest.raises(ValueError):
        coerce_int32(INT32_MAX + 1, field_name="a")


def test_require_non_empty_text():
    assert require_non_empty_text("  mission  ", field_name="name") == "mission"
    with pytest.raises(ValueError):
        require_non_empty_text("   ", field_name="name")
    with pytest.raises(ValueError):
        require_non_empty_text(123, field_name="name")
