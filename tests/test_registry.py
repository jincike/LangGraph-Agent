from tools.registry import ToolRegistry


def test_registry_supports_duplicate_reimport_without_duplication():
    registry = ToolRegistry()

    @registry.register(category="math")
    def tool_a():
        return "v1"

    @registry.register(category="math")
    def tool_a():
        return "v2"

    tools = registry.get_tools()
    assert len(tools) == 1
    assert tools[0]() == "v2"


def test_registry_enable_disable():
    registry = ToolRegistry()

    @registry.register(category="backend")
    def demo_tool():
        return "ok"

    assert len(registry.get_tools()) == 1
    assert registry.set_enabled("demo_tool", False) is True
    assert registry.get_tools() == []
    assert registry.set_enabled("demo_tool", True) is True
    assert len(registry.get_tools()) == 1
    assert registry.set_enabled("not_exists", False) is False
