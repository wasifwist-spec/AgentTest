"""
Presentation generator module.
"""
import json
import logging
from typing import Dict, Any, Optional, List
from src.services.ai.orchestrator import ai_orchestrator
from src.services.research import research_service
from src.schemas.presentation import PresentationOutput

logger = logging.getLogger(__name__)


class PresentationGenerator:
    """Generates presentation slides based on topic, input information, and/or YouTube videos."""

    async def generate(
        self,
        topic: str,
        num_slides: int = 15,
        input_information: str = None,
        youtube_urls: List[str] = None,
        custom_title: str = None
    ) -> tuple[PresentationOutput, str, str, int]:
        """
        Generate a presentation.

        Args:
            topic: Topic for the presentation
            num_slides: Target number of slides
            input_information: Additional information to include
            youtube_urls: YouTube video URLs to extract content from
            custom_title: Optional custom title

        Returns:
            Tuple of (presentation_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Build content sources
        content_sources = []

        # Add topic research if needed
        if not input_information and not youtube_urls:
            logger.info(f"No input provided, researching topic: {topic}")
            enriched_content = await research_service.research_topic(topic)
            content_sources.append(f"Research on topic:\n{enriched_content}")

        # Add input information
        if input_information:
            content_sources.append(f"Provided information:\n{input_information}")

        # Add YouTube content placeholder (actual transcription would require YouTube API)
        if youtube_urls:
            youtube_info = "\n".join([f"- {url}" for url in youtube_urls])
            content_sources.append(f"YouTube videos to reference:\n{youtube_info}\n(Note: Extract key concepts and themes)")

        combined_content = "\n\n".join(content_sources)

        system_prompt = """You are an expert medical educator creating engaging presentations.
Generate a comprehensive presentation with:
- Clear, concise slide titles
- Bullet points for each slide (3-5 points per slide)
- Speaker notes with additional context
- Learning objectives
- Key takeaways
- Relevant references

The presentation should be:
- Visually organized (content suitable for slides)
- Medically accurate
- Appropriate for medical students and residents
- Engaging and well-structured"""

        user_prompt = f"""Create a presentation about: {topic}

Target number of slides: {num_slides}

Content to include:
{combined_content}

Generate a complete presentation following this exact JSON structure:
{{
  "title": "Presentation title",
  "subtitle": "Optional subtitle",
  "learning_objectives": [
    "Learning objective 1",
    "Learning objective 2",
    ...2-5 objectives
  ],
  "slides": [
    {{
      "slide_number": 1,
      "title": "Slide title",
      "content": [
        "Bullet point 1",
        "Bullet point 2",
        "Bullet point 3"
      ],
      "speaker_notes": "Notes for the presenter..."
    }},
    ...{num_slides} slides total
  ],
  "key_takeaways": [
    "Key takeaway 1",
    "Key takeaway 2",
    "Key takeaway 3"
  ],
  "references": [
    "Reference 1",
    "Reference 2"
  ]
}}

IMPORTANT:
- Create approximately {num_slides} slides (can be ±2 slides)
- Each slide should have 3-5 bullet points
- Include an opening slide, content slides, and a closing/summary slide
- Keep text concise and suitable for visual presentation
- Include speaker notes with additional context"""

        # Generate with AI
        output_dict, provider, model = await ai_orchestrator.generate_structured_output(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=6000,
        )

        # Override title if custom title provided
        if custom_title:
            output_dict["title"] = custom_title

        # Validate and parse output
        try:
            presentation = PresentationOutput(**output_dict)
        except Exception as e:
            logger.error(f"Presentation validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated presentation failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Presentation generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return presentation, provider, model, generation_time_ms


# Global presentation generator instance
presentation_generator = PresentationGenerator()
