from dataclasses import dataclass
from string import Formatter


@dataclass(frozen=True)
class MCPPromptConfig:
    name: str
    description: str
    template: str

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Prompt name cannot be empty")

        if not self.description.strip():
            raise ValueError("Prompt description cannot be empty")

        if not self.template.strip():
            raise ValueError("Prompt template cannot be empty")

    def get_required_arguments(self):
        return {
            field_name
            for _, field_name, _, _ in Formatter().parse(self.template)
            if field_name is not None
        }


class MCPPromptRegistry:
    def __init__(self):
        self._prompts = {}

    def register_prompt(self, config: MCPPromptConfig):
        if not isinstance(config, MCPPromptConfig):
            raise TypeError("Config must be an MCPPromptConfig")

        if config.name in self._prompts:
            raise ValueError(f"Prompt already registered: {config.name}")

        self._prompts[config.name] = config
        return config

    def get_prompt(self, name: str, arguments: dict | None = None):
        if name not in self._prompts:
            raise KeyError(f"Prompt not found: {name}")

        config = self._prompts[name]
        arguments = arguments or {}

        required = config.get_required_arguments()
        supplied = set(arguments)

        missing = required - supplied
        unexpected = supplied - required

        if missing:
            raise ValueError(
                f"Missing prompt arguments: {', '.join(sorted(missing))}"
            )

        if unexpected:
            raise ValueError(
                f"Unexpected prompt arguments: {', '.join(sorted(unexpected))}"
            )

        return config.template.format(**arguments)

    def list_prompts(self):
        return list(self._prompts.values())

    def get_summary(self):
        return {
            "prompt_count": len(self._prompts),
            "prompts": [
                {
                    "name": prompt.name,
                    "description": prompt.description,
                    "required_arguments": sorted(
                        prompt.get_required_arguments()
                    ),
                }
                for prompt in self._prompts.values()
            ],
        }