"""
Base LLM Provider Interface
Defines the standard contract and data models for all interchangeable AI model providers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import os


class ToolCall:
    def __init__(self, name: str, arguments: Dict[str, Any], call_id: Optional[str] = None):
        self.name = name
        self.arguments = arguments
        self.call_id = call_id or f"call_{name}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "arguments": self.arguments,
            "id": self.call_id
        }


class LLMResponse:
    def __init__(
        self,
        content: str,
        tool_calls: Optional[List[ToolCall]] = None,
        model: str = "",
        provider: str = "",
        usage: Optional[Dict[str, int]] = None,
        raw_response: Optional[Any] = None
    ):
        self.content = content
        self.tool_calls = tool_calls or []
        self.model = model
        self.provider = provider
        self.usage = usage or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        self.raw_response = raw_response

    @property
    def has_tool_calls(self) -> bool:
        return len(self.tool_calls) > 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "tool_calls": [tc.to_dict() for tc in self.tool_calls],
            "model": self.model,
            "provider": self.provider,
            "usage": self.usage
        }


class BaseLLMProvider(ABC):
    """
    Abstract Base Provider. All providers (Gemini, Anthropic, OpenAI, OpenCode, Ollama) implement this contract.
    """

    def __init__(
        self,
        model_name: str,
        api_key: Optional[str] = None,
        api_endpoint: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        extra_config: Optional[Dict[str, Any]] = None
    ):
        self.model_name = model_name
        self.api_key = api_key or ""
        self.api_endpoint = api_endpoint or ""
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.extra_config = extra_config or {}

    @abstractmethod
    def get_provider_type(self) -> str:
        """Returns the provider type identifier (e.g. GEMINI, ANTHROPIC, OPENAI, OPENCODE, OLLAMA)."""
        pass

    @abstractmethod
    def generate_chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        """
        Executes a chat completion request and returns a normalized LLMResponse.
        """
        pass

    @abstractmethod
    def test_connection(self) -> tuple[bool, str]:
        """
        Pings the provider service and returns (success: bool, status_message: str).
        """
        pass
