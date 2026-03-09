from django.conf import settings

from .base import ProviderConfigurationError
from .deterministic import DeterministicSectionProvider
from .openai_chatgpt import OpenAIChatGPTSectionProvider
from .openai_compatible import OpenAICompatibleSectionProvider


def get_provider(provider_name: str | None = None):
    selected = provider_name or settings.GENERATION_PROVIDER

    if selected == "openai":
        return OpenAIChatGPTSectionProvider(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
            base_url=settings.OPENAI_BASE_URL,
        )
    if selected == "openai_compatible":
        return OpenAICompatibleSectionProvider(
            api_key=settings.ALT_LLM_API_KEY,
            model=settings.ALT_LLM_MODEL,
            base_url=settings.ALT_LLM_BASE_URL,
        )
    if selected == "deterministic":
        return DeterministicSectionProvider()

    raise ProviderConfigurationError(
        f"Unsupported GENERATION_PROVIDER '{selected}'. "
        "Use one of: openai, openai_compatible, deterministic."
    )
