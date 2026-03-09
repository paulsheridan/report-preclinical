from openai import OpenAI

from .base import GenerationOutput, PromptPackage, ProviderConfigurationError


class OpenAIChatGPTSectionProvider:
    provider_name = "openai"

    def __init__(self, *, api_key: str, model: str, base_url: str = ""):
        if not api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is required for provider 'openai'.")
        if not model:
            raise ProviderConfigurationError("OPENAI_MODEL is required for provider 'openai'.")

        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        self.client = OpenAI(**kwargs)
        self.model = model

    def generate_section(self, prompt: PromptPackage) -> GenerationOutput:
        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": prompt.system_prompt},
                {"role": "user", "content": prompt.user_prompt},
            ],
            temperature=0.2,
        )

        content = response.output_text.strip()
        usage = {
            "input_tokens": getattr(response.usage, "input_tokens", 0),
            "output_tokens": getattr(response.usage, "output_tokens", 0),
            "total_tokens": getattr(response.usage, "total_tokens", 0),
        }
        return GenerationOutput(
            content=content,
            model_name=self.model,
            confidence=0.82,
            token_usage=usage,
        )
