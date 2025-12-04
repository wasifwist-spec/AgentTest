"""
Anthropic Claude service implementation.
"""
from typing import Dict, Any, Optional
import json
from anthropic import AsyncAnthropic
from src.services.ai.base import BaseAIService
from src.config.settings import settings


class AnthropicService(BaseAIService):
    """Anthropic Claude 3.7 Sonnet service."""

    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-7-sonnet-20250219"

    async def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate a text completion using Claude."""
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

    async def generate_structured_output(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> Dict[str, Any]:
        """Generate structured JSON output using Claude."""
        # Add schema to prompt if provided
        full_prompt = prompt
        if schema:
            full_prompt += f"\n\nPlease respond with a valid JSON object matching this schema:\n{json.dumps(schema, indent=2)}\n\nRespond ONLY with the JSON object, no additional text."

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": full_prompt}]
        }

        if system_prompt:
            kwargs["system"] = system_prompt

        response = await self.client.messages.create(**kwargs)
        content = response.content[0].text

        # Extract JSON from response (Claude might wrap it in markdown)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        return json.loads(content)

    def get_provider_name(self) -> str:
        """Get the provider name."""
        return "anthropic"

    def get_model_name(self) -> str:
        """Get the model name."""
        return self.model
