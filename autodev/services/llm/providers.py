"""
LLM Provider implementations
Supports multiple LLM providers (OpenAI, Anthropic, local models)
"""

import logging
from abc import ABC, abstractmethod
from typing import Optional
import os

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    """Base class for LLM providers"""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Generate text from the LLM

        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text
        """
        pass


class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT provider"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4-turbo-preview"):
        """
        Initialize OpenAI provider

        Args:
            api_key: OpenAI API key (defaults to env variable)
            model: Model name
        """
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")

        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        self.model = model
        self.client = AsyncOpenAI(api_key=self.api_key)
        logger.info(f"Initialized OpenAI provider with model: {model}")

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate text using OpenAI API"""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}", exc_info=True)
            raise


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude provider"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229"):
        """
        Initialize Anthropic provider

        Args:
            api_key: Anthropic API key (defaults to env variable)
            model: Model name
        """
        try:
            from anthropic import AsyncAnthropic
        except ImportError:
            raise ImportError("Anthropic package not installed. Run: pip install anthropic")

        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key not provided")

        self.model = model
        self.client = AsyncAnthropic(api_key=self.api_key)
        logger.info(f"Initialized Anthropic provider with model: {model}")

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate text using Anthropic API"""
        try:
            kwargs = {
                "model": self.model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [{"role": "user", "content": prompt}]
            }

            if system_prompt:
                kwargs["system"] = system_prompt

            response = await self.client.messages.create(**kwargs)

            return response.content[0].text

        except Exception as e:
            logger.error(f"Error calling Anthropic API: {e}", exc_info=True)
            raise


class LocalModelProvider(BaseLLMProvider):
    """Local model provider (e.g., using Ollama, llama.cpp, etc.)"""

    def __init__(self, model_name: str = "codellama", base_url: str = "http://localhost:11434"):
        """
        Initialize local model provider

        Args:
            model_name: Name of the local model
            base_url: Base URL for the local model server
        """
        self.model_name = model_name
        self.base_url = base_url
        logger.info(f"Initialized local model provider: {model_name} at {base_url}")

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate text using local model (via Ollama API)"""
        try:
            import aiohttp

            # Combine system and user prompts
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": full_prompt,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens
                        }
                    }
                ) as response:
                    result = await response.json()
                    return result.get("response", "")

        except Exception as e:
            logger.error(f"Error calling local model: {e}", exc_info=True)
            raise


class LLMProviderFactory:
    """Factory for creating LLM providers"""

    @staticmethod
    def create_provider(provider_type: str, **kwargs) -> BaseLLMProvider:
        """
        Create an LLM provider

        Args:
            provider_type: Type of provider ('openai', 'anthropic', 'local')
            **kwargs: Additional arguments for the provider

        Returns:
            LLM provider instance
        """
        providers = {
            "openai": OpenAIProvider,
            "anthropic": AnthropicProvider,
            "local": LocalModelProvider
        }

        provider_class = providers.get(provider_type.lower())
        if not provider_class:
            raise ValueError(f"Unknown provider type: {provider_type}")

        return provider_class(**kwargs)


# Example usage
if __name__ == "__main__":
    import asyncio

    async def test_provider():
        # Test OpenAI provider
        provider = LLMProviderFactory.create_provider("openai")

        response = await provider.generate(
            prompt="Write a simple Python function to calculate factorial",
            system_prompt="You are a helpful coding assistant",
            temperature=0.3
        )

        print("Response:", response)

    asyncio.run(test_provider())
