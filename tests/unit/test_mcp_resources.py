import pytest

from aura.mcp.resources import (
    MCPResourceConfig,
    MCPResourceRegistry,
)


@pytest.fixture
def registry():
    return MCPResourceRegistry()


@pytest.fixture
def resource_config():
    return MCPResourceConfig(
        uri="aura://knowledge/project",
        name="AURA Project Knowledge",
        description="AURA project information",
    )


def test_default_mime_type(resource_config):
    assert resource_config.mime_type == "text/plain"


def test_custom_mime_type():
    config = MCPResourceConfig(
        uri="aura://data/config",
        name="Configuration",
        description="Application configuration",
        mime_type="application/json",
    )

    assert config.mime_type == "application/json"


def test_empty_uri():
    with pytest.raises(ValueError):
        MCPResourceConfig(
            uri="",
            name="Test",
            description="Test resource",
        )


def test_empty_name():
    with pytest.raises(ValueError):
        MCPResourceConfig(
            uri="aura://test",
            name="",
            description="Test resource",
        )


def test_empty_description():
    with pytest.raises(ValueError):
        MCPResourceConfig(
            uri="aura://test",
            name="Test",
            description="",
        )


def test_uri_requires_scheme():
    with pytest.raises(ValueError):
        MCPResourceConfig(
            uri="invalid-uri",
            name="Test",
            description="Test resource",
        )


def test_empty_mime_type():
    with pytest.raises(ValueError):
        MCPResourceConfig(
            uri="aura://test",
            name="Test",
            description="Test resource",
            mime_type="",
        )


def test_register_resource(registry, resource_config):
    result = registry.register_resource(
        resource_config,
        "AURA project information",
    )

    assert result == resource_config


def test_get_resource(registry, resource_config):
    registry.register_resource(
        resource_config,
        "AURA project information",
    )

    assert registry.get_resource(
        "aura://knowledge/project"
    ) == "AURA project information"


def test_duplicate_resource_registration(registry, resource_config):
    registry.register_resource(resource_config, "First")

    with pytest.raises(ValueError):
        registry.register_resource(resource_config, "Second")


def test_resource_content_must_be_string(registry, resource_config):
    with pytest.raises(TypeError):
        registry.register_resource(resource_config, 123)


def test_resource_must_have_valid_config(registry):
    with pytest.raises(TypeError):
        registry.register_resource("invalid", "content")


def test_list_resources(registry, resource_config):
    registry.register_resource(resource_config, "Project data")

    resources = registry.list_resources()

    assert len(resources) == 1
    assert resources[0].uri == "aura://knowledge/project"


def test_get_unknown_resource(registry):
    with pytest.raises(KeyError):
        registry.get_resource("aura://unknown")


def test_empty_registry_summary(registry):
    summary = registry.get_summary()

    assert summary["resource_count"] == 0
    assert summary["resources"] == []


def test_resource_summary(registry, resource_config):
    registry.register_resource(resource_config, "Project data")

    summary = registry.get_summary()

    assert summary["resource_count"] == 1
    assert summary["resources"][0]["name"] == "AURA Project Knowledge"

from aura.mcp.server import AURAMCPServer


@pytest.mark.asyncio
async def test_fastmcp_resource_registration():
    server = AURAMCPServer()

    config = MCPResourceConfig(
        uri="aura://knowledge/test",
        name="Test Knowledge",
        description="Test resource exposed through MCP",
    )

    server.register_resource(config, "AURA MCP resource content")

    resources = await server.list_resources()

    resource_uris = [str(resource.uri) for resource in resources]

    assert "aura://knowledge/test" in resource_uris