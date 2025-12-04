"""
Web research service for topic enrichment.
"""
from typing import Optional
import logging
from tavily import TavilyClient
from src.config.settings import settings

logger = logging.getLogger(__name__)


class ResearchService:
    """
    Web research service using Tavily API.
    Enriches topics with online information when educators provide minimal input.
    """

    def __init__(self):
        self.client = None
        if settings.TAVILY_API_KEY and settings.TAVILY_API_KEY != "tvly-placeholder-key":
            try:
                self.client = TavilyClient(api_key=settings.TAVILY_API_KEY)
                logger.info("Tavily research service initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Tavily service: {e}")

    async def research_topic(self, topic: str, max_results: int = 5) -> str:
        """
        Research a topic and return summarized information.

        Args:
            topic: The topic to research
            max_results: Maximum number of search results to include

        Returns:
            Enriched content about the topic
        """
        if not self.client:
            logger.warning("Tavily API not configured, using basic topic description")
            return f"Topic: {topic}\n\nNote: Web research unavailable. Please provide more detailed information about this topic."

        try:
            # Search for the topic
            response = self.client.search(
                query=topic,
                search_depth="advanced",
                max_results=max_results,
                include_answer=True,
            )

            # Extract and format results
            enriched_content = f"# {topic}\n\n"

            # Add AI-generated answer if available
            if response.get("answer"):
                enriched_content += f"## Overview\n{response['answer']}\n\n"

            # Add key findings from search results
            if response.get("results"):
                enriched_content += "## Key Information\n\n"
                for idx, result in enumerate(response["results"][:3], 1):
                    title = result.get("title", "")
                    content = result.get("content", "")
                    enriched_content += f"{idx}. **{title}**\n{content}\n\n"

            logger.info(f"Successfully researched topic: {topic}")
            return enriched_content

        except Exception as e:
            logger.error(f"Research failed for topic '{topic}': {e}")
            return f"Topic: {topic}\n\nNote: Web research encountered an error. Please provide more detailed information about this topic."

    def is_topic_only_input(self, input_text: str) -> bool:
        """
        Determine if the input is just a topic name vs detailed information.

        Args:
            input_text: The input text to analyze

        Returns:
            True if it appears to be just a topic name, False if it's detailed content
        """
        # Simple heuristic: if input is short and has no detailed structure, it's likely just a topic
        words = input_text.strip().split()

        # Very short input (1-5 words) is likely just a topic
        if len(words) <= 5:
            return True

        # If it has multiple sentences or paragraphs, it's likely detailed content
        if "\n\n" in input_text or ". " in input_text:
            return False

        # If it's 6-15 words without punctuation, still likely just a topic
        if len(words) <= 15 and not any(char in input_text for char in ".:;!?"):
            return True

        return False


# Global research service instance
research_service = ResearchService()
