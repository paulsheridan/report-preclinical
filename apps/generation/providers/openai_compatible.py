from .openai_chatgpt import OpenAIChatGPTSectionProvider


class OpenAICompatibleSectionProvider(OpenAIChatGPTSectionProvider):
    provider_name = "openai_compatible"
