import pytest

import tools.mission_tool as mission_tool
import tools.multiply_tool as multiply_tool


def test_multiply_fun_normalizes_int_inputs(monkeypatch):
    class DummyClient:
        def multiply(self, a, b):
            return a * b

    monkeypatch.setattr(multiply_tool, "_get_client", lambda: DummyClient())
    assert multiply_tool.multiply_fun("3", 4.0) == 12


def test_multiply_fun_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        multiply_tool.multiply_fun(3.5, 4)


def test_create_mission_normalizes_name(monkeypatch):
    captured = {}

    class DummyClient:
        def create_mission(self, name):
            captured["name"] = name
            return {"status": "success", "id": 1}

    monkeypatch.setattr(mission_tool, "_get_client", lambda: DummyClient())
    assert mission_tool.create_mission("  daily backup  ") == "success"
    assert captured["name"] == "daily backup"


def test_create_mission_rejects_empty_name():
    with pytest.raises(ValueError):
        mission_tool.create_mission("   ")
