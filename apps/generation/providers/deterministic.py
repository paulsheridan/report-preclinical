from .base import GenerationOutput, PromptPackage


class DeterministicSectionProvider:
    provider_name = "deterministic"

    def generate_section(self, prompt: PromptPackage) -> GenerationOutput:
        return GenerationOutput(
            content=prompt.user_prompt,
            model_name="deterministic-v1",
            confidence=0.72,
            token_usage={},
        )
