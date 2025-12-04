"""
AI Orchestrator - manages AI providers with fallback logic.
"""
from typing import Dict, Any, Optional
import logging
from src.services.ai.base import BaseAIService, AIProvider
from src.services.ai.openai_service import OpenAIService
from src.services.ai.anthropic_service import AnthropicService
from src.config.settings import settings

logger = logging.getLogger(__name__)


class AIOrchestrator:
    """
    AI orchestrator that manages multiple AI providers with fallback.
    Primary: OpenAI GPT-4o
    Fallback: Anthropic Claude 3.7 Sonnet
    """

    def __init__(self):
        self.primary_service: Optional[BaseAIService] = None
        self.fallback_service: Optional[BaseAIService] = None

        # Initialize OpenAI as primary
        try:
            if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "sk-placeholder-key":
                self.primary_service = OpenAIService()
                logger.info("OpenAI service initialized as primary")
        except Exception as e:
            logger.warning(f"Failed to initialize OpenAI service: {e}")

        # Initialize Anthropic as fallback
        try:
            if settings.ANTHROPIC_API_KEY and settings.ANTHROPIC_API_KEY != "sk-placeholder-key":
                self.fallback_service = AnthropicService()
                logger.info("Anthropic service initialized as fallback")
        except Exception as e:
            logger.warning(f"Failed to initialize Anthropic service: {e}")

        if not self.primary_service and not self.fallback_service:
            logger.error("No AI services available! Please configure API keys.")

    async def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> tuple[str, str, str]:
        """
        Generate a text completion with automatic fallback.

        Returns: (content, provider_name, model_name)
        """
        # Try primary service
        if self.primary_service:
            try:
                content = await self.primary_service.generate_completion(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return (
                    content,
                    self.primary_service.get_provider_name(),
                    self.primary_service.get_model_name()
                )
            except Exception as e:
                logger.error(f"Primary AI service failed: {e}")

        # Fallback to secondary service
        if self.fallback_service:
            try:
                content = await self.fallback_service.generate_completion(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                logger.info("Used fallback AI service")
                return (
                    content,
                    self.fallback_service.get_provider_name(),
                    self.fallback_service.get_model_name()
                )
            except Exception as e:
                logger.error(f"Fallback AI service failed: {e}")
                raise

        raise RuntimeError("No AI services available")

    async def generate_structured_output(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> tuple[Dict[str, Any], str, str]:
        """
        Generate structured JSON output with automatic fallback.

        Returns: (output_dict, provider_name, model_name)
        """
        # Try primary service
        if self.primary_service:
            try:
                output = await self.primary_service.generate_structured_output(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    schema=schema,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return (
                    output,
                    self.primary_service.get_provider_name(),
                    self.primary_service.get_model_name()
                )
            except Exception as e:
                logger.error(f"Primary AI service failed: {e}")

        # Fallback to secondary service
        if self.fallback_service:
            try:
                output = await self.fallback_service.generate_structured_output(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    schema=schema,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                logger.info("Used fallback AI service")
                return (
                    output,
                    self.fallback_service.get_provider_name(),
                    self.fallback_service.get_model_name()
                )
            except Exception as e:
                logger.error(f"Fallback AI service failed: {e}")
                raise

        raise RuntimeError("No AI services available")


# Global orchestrator instance
ai_orchestrator = AIOrchestrator()
