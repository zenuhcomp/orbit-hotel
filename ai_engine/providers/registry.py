"""
LLM Provider Registry & Factory
Provides seamless interchangeability between Gemini, Anthropic, OpenAI, OpenCode, and Ollama.
Allows seamless addition of future AI providers without changing agent process flows.
"""

from typing import Dict, Type, Optional
from .base import BaseLLMProvider
from .gemini import GeminiProvider
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider
from .opencode import OpenCodeProvider
from .ollama import OllamaProvider


class LLMProviderRegistry:
    _registry: Dict[str, Type[BaseLLMProvider]] = {
        'GEMINI': GeminiProvider,
        'ANTHROPIC': AnthropicProvider,
        'OPENAI': OpenAIProvider,
        'OPENCODE': OpenCodeProvider,
        'OLLAMA': OllamaProvider,
        'CUSTOM': OpenAIProvider,
    }

    @classmethod
    def register_provider(cls, provider_type: str, provider_class: Type[BaseLLMProvider]) -> None:
        """
        Dynamically registers a new LLM provider type (e.g. 'MISTRAL', 'COHERE', 'GROQ')
        without modifying existing core process flows.
        """
        cls._registry[provider_type.upper()] = provider_class

    @classmethod
    def get_provider_class(cls, provider_type: str) -> Type[BaseLLMProvider]:
        return cls._registry.get(provider_type.upper(), GeminiProvider)

    @classmethod
    def create_from_config(cls, config) -> BaseLLMProvider:
        """
        Instantiates a BaseLLMProvider from an AIProviderConfig Django model instance.
        """
        if not config:
            return cls.get_active_default_provider()

        provider_cls = cls.get_provider_class(config.provider_type)
        return provider_cls(
            model_name=config.model_name,
            api_key=config.api_key,
            api_endpoint=config.api_endpoint,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            extra_config=config.extra_config
        )

    @classmethod
    def get_active_default_provider(cls) -> BaseLLMProvider:
        """
        Retrieves the global default active AI provider from the database,
        or falls back to Google Gemini default.
        """
        from ai_engine.models import AIProviderConfig
        active_config = AIProviderConfig.objects.filter(is_active_default=True, is_enabled=True).first()
        if active_config:
            return cls.create_from_config(active_config)

        # Fallback to first enabled config
        first_enabled = AIProviderConfig.objects.filter(is_enabled=True).first()
        if first_enabled:
            return cls.create_from_config(first_enabled)

        # Standalone default Gemini provider
        return GeminiProvider(model_name="gemini-1.5-flash")

    @classmethod
    def get_agent_provider(cls, agent) -> BaseLLMProvider:
        """
        Returns the specific provider assigned to this agent, or falls back to the global active default.
        """
        if agent and getattr(agent, 'provider', None) and agent.provider.is_enabled:
            return cls.create_from_config(agent.provider)
        return cls.get_active_default_provider()

    @classmethod
    def list_supported_providers(cls) -> Dict[str, str]:
        return {
            'GEMINI': 'Google Gemini (Gemini 2.0 / 1.5 Pro / Flash)',
            'ANTHROPIC': 'Anthropic Claude (Claude 3.5 Sonnet / Opus / Haiku)',
            'OPENAI': 'OpenAI (GPT-4o / GPT-4o-mini / o1 / o3)',
            'OPENCODE': 'OpenCode / DeepSeek (DeepSeek V3 / R1 / Custom OSS)',
            'OLLAMA': 'Ollama (Local Private Self-Hosted Models)',
            'CUSTOM': 'Custom OpenAI-Compatible Gateway / Proxy',
        }
