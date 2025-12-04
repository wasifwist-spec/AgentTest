"""
Writing feedback generator module.
"""
import json
import logging
from typing import Dict, Any
from src.services.ai.orchestrator import ai_orchestrator
from src.schemas.writing_feedback import WritingFeedbackOutput

logger = logging.getLogger(__name__)


class WritingFeedbackGenerator:
    """Generates detailed feedback on student writing based on custom criteria."""

    async def generate(
        self,
        student_writing: str,
        criteria: list[str],
        custom_title: str = None,
        assignment_context: str = None
    ) -> tuple[WritingFeedbackOutput, str, str, int]:
        """
        Generate writing feedback.

        Args:
            student_writing: The student's writing to evaluate
            criteria: List of criteria to evaluate against
            custom_title: Optional custom title
            assignment_context: Optional context about the assignment

        Returns:
            Tuple of (feedback_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Build context information
        context_info = f"\n\nAssignment Context: {assignment_context}" if assignment_context else ""

        # Build criteria list
        criteria_list = "\n".join([f"- {criterion}" for criterion in criteria])

        system_prompt = """You are an expert medical educator providing constructive feedback on student writing.
Provide detailed, actionable feedback that:
- Highlights specific strengths with examples
- Identifies areas for improvement with concrete suggestions
- Maintains an encouraging and supportive tone
- Focuses on medical accuracy, clinical reasoning, and professional communication
- Provides specific recommendations for improvement

Your feedback should be at the level appropriate for medical students and residents."""

        user_prompt = f"""Provide detailed feedback on the following student writing:

{student_writing}
{context_info}

Evaluate the writing based on these criteria:
{criteria_list}

Generate comprehensive feedback following this exact JSON structure:
{{
  "title": "Feedback on [assignment/topic]",
  "overall_summary": "2-3 paragraphs providing an overall assessment of the writing quality...",
  "strengths": [
    "Specific strength 1 with example",
    "Specific strength 2 with example",
    ...2-5 strengths
  ],
  "areas_for_improvement": [
    "Specific area 1 needing improvement",
    "Specific area 2 needing improvement",
    ...2-5 areas
  ],
  "criterion_feedback": [
    {{
      "criterion_name": "Criterion name",
      "score": 8,
      "feedback": "Detailed feedback for this criterion...",
      "suggestions": [
        "Specific suggestion 1",
        "Specific suggestion 2"
      ]
    }},
    ...one entry for each criterion provided
  ],
  "overall_score": 85,
  "recommendations": "Specific recommendations for next steps and how to improve..."
}}

IMPORTANT:
- Provide feedback for EACH criterion listed
- Be specific and cite examples from the student's writing
- Scores should be out of 10 for each criterion
- Overall score should be out of 100
- Be constructive and encouraging while identifying areas for growth"""

        # Generate with AI
        output_dict, provider, model = await ai_orchestrator.generate_structured_output(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=4000,
        )

        # Override title if custom title provided
        if custom_title:
            output_dict["title"] = custom_title

        # Validate and parse output
        try:
            feedback = WritingFeedbackOutput(**output_dict)
        except Exception as e:
            logger.error(f"Writing feedback validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated feedback failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Writing feedback generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return feedback, provider, model, generation_time_ms


# Global writing feedback generator instance
writing_feedback_generator = WritingFeedbackGenerator()
