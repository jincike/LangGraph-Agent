# Observability module
from .logger import setup_logging, get_logger


def get_tracer():
    """Lazy import tracer to keep logger-only paths dependency-light."""
    from .tracer import get_tracer as _get_tracer
    return _get_tracer()

__all__ = ["setup_logging", "get_logger", "get_tracer"]
