from types import SimpleNamespace

import pytest

import client.service_client as service_client_module


def test_service_client_uses_http_when_grpc_disabled(monkeypatch):
    monkeypatch.setattr(
        service_client_module,
        "get_settings",
        lambda: SimpleNamespace(USE_GRPC=False),
    )
    monkeypatch.setattr(service_client_module, "_create_http_client", lambda: "HTTP")

    client = service_client_module.ServiceClient()
    assert client == "HTTP"


def test_service_client_uses_grpc_when_available(monkeypatch):
    monkeypatch.setattr(
        service_client_module,
        "get_settings",
        lambda: SimpleNamespace(USE_GRPC=True),
    )
    monkeypatch.setattr(service_client_module, "_create_grpc_client", lambda: "GRPC")

    client = service_client_module.ServiceClient()
    assert client == "GRPC"


def test_service_client_fallbacks_to_http_on_import_error(monkeypatch):
    monkeypatch.setattr(
        service_client_module,
        "get_settings",
        lambda: SimpleNamespace(USE_GRPC=True),
    )

    def _raise_import_error():
        raise ImportError("missing grpc dependency")

    monkeypatch.setattr(service_client_module, "_create_grpc_client", _raise_import_error)
    monkeypatch.setattr(service_client_module, "_create_http_client", lambda: "HTTP")

    client = service_client_module.ServiceClient()
    assert client == "HTTP"


def test_service_client_does_not_swallow_non_import_errors(monkeypatch):
    monkeypatch.setattr(
        service_client_module,
        "get_settings",
        lambda: SimpleNamespace(USE_GRPC=True),
    )

    def _raise_runtime_error():
        raise RuntimeError("grpc constructor failed")

    monkeypatch.setattr(service_client_module, "_create_grpc_client", _raise_runtime_error)

    with pytest.raises(RuntimeError, match="grpc constructor failed"):
        service_client_module.ServiceClient()
