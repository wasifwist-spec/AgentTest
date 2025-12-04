"""
OpenAI service implementation.
"""
from typing import Dict, Any, Optional
import json
from openai import AsyncOpenAI
from src.services.ai.base import BaseAIService
from src.config.settings import settings


class OpenAIService(BaseAIService):
    """OpenAI GPT-4o service."""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"

    async def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate a text completion using GPT-4o."""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content

    async def generate_structured_output(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> Dict[str, Any]:
        """Generate structured JSON output using GPT-4o."""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Add schema to prompt if provided
        full_prompt = prompt
        if schema:
            full_prompt += f"\n\nPlease respond with a JSON object matching this schema:\n{json.dumps(schema, indent=2)}"

        messages.append({"role": "user", "content": full_prompt})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        return json.loads(content)

    def get_provider_name(self) -> str:
        """Get the provider name."""
        return "openai"

    def get_model_name(self) -> str:
        """Get the model name."""
        return self.model
