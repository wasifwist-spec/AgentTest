"""
Report card comment generator module.
"""
import json
import logging
from typing import Dict, Any, Optional
from src.services.ai.orchestrator import ai_orchestrator
from src.schemas.report_card_comment import ReportCardCommentOutput

logger = logging.getLogger(__name__)


class ReportCardCommentGenerator:
    """Generates report card comments based on student strengths and growth areas."""

    async def generate(
        self,
        strengths: list[str],
        growth_areas: list[str],
        student_name: str = None,
        subject_area: str = None,
        tone: str = "encouraging",
        comment_length: str = "medium",
        additional_context: str = None,
        custom_title: str = None
    ) -> tuple[ReportCardCommentOutput, str, str, int]:
        """
        Generate report card comments.

        Args:
            strengths: Student strengths to highlight
            growth_areas: Areas where student needs to grow
            student_name: Student name (optional)
            subject_area: Subject area (optional)
            tone: Desired tone
            comment_length: Desired length (brief/medium/detailed)
            additional_context: Additional context
            custom_title: Optional custom title

        Returns:
            Tuple of (comment_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Build student reference
        student_ref = student_name if student_name else "the student"

        # Build subject information
        subject_info = f" in {subject_area}" if subject_area else ""

        # Build strengths and growth lists
        strengths_list = "\n".join([f"- {strength}" for strength in strengths])
        growth_list = "\n".join([f"- {area}" for area in growth_areas])

        # Build context
        context_info = f"\n\nAdditional Context:\n{additional_context}" if additional_context else ""

        # Determine target sentence count
        length_guide = {
            "brief": "2-3 sentences",
            "medium": "4-6 sentences",
            "detailed": "7-10 sentences"
        }
        target_length = length_guide.get(comment_length, "4-6 sentences")

        system_prompt = """You are an experienced medical educator writing professional report card comments.
Create comments that:
- Balance strengths and areas for growth
- Use professional, constructive language
- Are specific and evidence-based
- Encourage continued development
- Maintain appropriate tone
- Are suitable for medical education context
- Follow standard report card comment conventions"""

        user_prompt = f"""Write a report card comment for {student_ref}{subject_info}.

STRENGTHS:
{strengths_list}

AREAS FOR GROWTH:
{growth_list}

DESIRED TONE: {tone}
TARGET LENGTH: {target_length}
{context_info}

Generate the comment following this exact JSON structure:
{{
  "title": "{student_ref}{subject_info} - Report Card Comment",
  "overall_comment": "The complete report card comment ({target_length})...",
  "strengths_highlighted": [
    "Strength 1 mentioned",
    "Strength 2 mentioned",
    ...
  ],
  "growth_areas_mentioned": [
    "Growth area 1 addressed",
    "Growth area 2 addressed",
    ...
  ],
  "tone": "{tone}",
  "alternative_versions": [
    "Alternative version 1 with slightly different approach/tone...",
    "Alternative version 2..."
  ]
}}

IMPORTANT:
- Write a cohesive, natural-sounding comment (not bullet points)
- Balance positive feedback with constructive growth areas
- Be specific and reference actual behaviors/skills
- Maintain {tone} tone throughout
- Keep to {target_length}
- Include 2-3 alternative versions
- Make it sound professional and thoughtful
- Use person-first language"""

        # Generate with AI
        output_dict, provider, model = await ai_orchestrator.generate_structured_output(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=3000,
        )

        # Override title if custom title provided
        if custom_title:
            output_dict["title"] = custom_title

        # Validate and parse output
        try:
            comment = ReportCardCommentOutput(**output_dict)
        except Exception as e:
            logger.error(f"Report card comment validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated comment failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Report card comment generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return comment, provider, model, generation_time_ms


# Global report card comment generator instance
report_card_comment_generator = ReportCardCommentGenerator()
