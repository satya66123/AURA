from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class MCPResourceConfig:
    uri: str
    name: str
    description: str
    mime_type: str = "text/plain"

    def __post_init__(self):
        if not self.uri.strip():
            raise ValueError("Resource URI cannot be empty")

        if not self.name.strip():
            raise ValueError("Resource name cannot be empty")

        if not self.description.strip():
            raise ValueError("Resource description cannot be empty")

        parsed_uri = urlparse(self.uri)

        if not parsed_uri.scheme:
            raise ValueError("Resource URI must contain a scheme")

        if not self.mime_type.strip():
            raise ValueError("Resource MIME type cannot be empty")


class MCPResourceRegistry:
    def __init__(self):
        self._resources = {}

    def register_resource(self, config: MCPResourceConfig, content: str):
        if not isinstance(config, MCPResourceConfig):
            raise TypeError("Config must be an MCPResourceConfig")

        if config.uri in self._resources:
            raise ValueError(f"Resource already registered: {config.uri}")

        if not isinstance(content, str):
            raise TypeError("Resource content must be a string")

        self._resources[config.uri] = {
            "config": config,
            "content": content,
        }

        return config

    def get_resource(self, uri: str):
        if uri not in self._resources:
            raise KeyError(f"Resource not found: {uri}")

        return self._resources[uri]["content"]

    def list_resources(self):
        return [
            item["config"]
            for item in self._resources.values()
        ]

    def get_summary(self):
        return {
            "resource_count": len(self._resources),
            "resources": [
                {
                    "uri": item["config"].uri,
                    "name": item["config"].name,
                    "mime_type": item["config"].mime_type,
                }
                for item in self._resources.values()
            ],
        }