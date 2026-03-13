INT32_MIN = -(2**31)
INT32_MAX = 2**31 - 1


def coerce_int32(value, *, field_name: str) -> int:
    """Convert input to int32 with strict validation."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer")

    if isinstance(value, int):
        converted = value
    elif isinstance(value, float):
        if not value.is_integer():
            raise ValueError(f"{field_name} must be an integer")
        converted = int(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError(f"{field_name} cannot be empty")
        try:
            converted = int(text)
        except ValueError as exc:
            raise ValueError(f"{field_name} must be an integer") from exc
    else:
        raise ValueError(f"{field_name} must be an integer")

    if not INT32_MIN <= converted <= INT32_MAX:
        raise ValueError(f"{field_name} out of int32 range")
    return converted


def require_non_empty_text(value, *, field_name: str, max_length: int = 128) -> str:
    """Validate non-empty text and normalize surrounding whitespace."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{field_name} cannot be empty")
    if len(normalized) > max_length:
        raise ValueError(f"{field_name} exceeds {max_length} characters")
    return normalized
