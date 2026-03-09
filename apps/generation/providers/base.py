from dataclasses import dataclass
from typing import Protocol


class ProviderConfigurationError(Exception):
    pass


@dataclass(frozen=True)
class PromptPackage:
    prompt_key: str
    prompt_version: int
    system_prompt: str
    user_prompt: str


@dataclass(frozen=True)
class GenerationOutput:
    content: str
    model_name: str
    confidence: float
    token_usage: dict


class SectionGenerationProvider(Protocol):
    provider_name: str

    def generate_section(self, prompt: PromptPackage) -> GenerationOutput: ...
