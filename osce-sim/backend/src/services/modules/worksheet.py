"""
Worksheet generator module.
"""
import json
import logging
from typing import Dict, Any
from src.services.ai.orchestrator import ai_orchestrator
from src.services.research import research_service
from src.schemas.worksheet import WorksheetOutput

logger = logging.getLogger(__name__)


class WorksheetGenerator:
    """Generates educational worksheets with questions and answers."""

    async def generate(
        self,
        topic_input: str,
        custom_title: str = None
    ) -> tuple[WorksheetOutput, str, str, int]:
        """
        Generate a complete worksheet.

        Args:
            topic_input: Topic name or detailed topic information
            custom_title: Optional custom worksheet title

        Returns:
            Tuple of (worksheet_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Step 1: Determine if we need to enrich the topic
        enriched_content = topic_input
        if research_service.is_topic_only_input(topic_input):
            logger.info(f"Topic-only input detected, researching: {topic_input}")
            enriched_content = await research_service.research_topic(topic_input)
        else:
            logger.info("Detailed content provided, using as-is")

        # Step 2: Generate worksheet using AI
        system_prompt = """You are an expert medical educator creating educational worksheets.
Generate a comprehensive worksheet with:
- A 2-3 paragraph overview of the topic
- 5 fill-in-the-blank questions with a word bank
- 5 multiple choice questions (4 options each, exactly 1 correct)
- 3 open-ended questions with sample answers and grading criteria

The worksheet should be educationally sound, medically accurate, and appropriate for medical students."""

        user_prompt = f"""Create a worksheet about the following topic:

{enriched_content}

Generate a complete worksheet following this exact JSON structure:
{{
  "title": "Worksheet title here",
  "topic_overview": "2-3 paragraphs explaining the topic...",
  "fill_in_blank_questions": [
    {{"question": "Question with ___ for blank", "answer": "correct answer"}},
    ...5 total
  ],
  "word_bank": ["word1", "word2", ...all answers],
  "multiple_choice_questions": [
    {{
      "question": "Question text",
      "options": [
        {{"option": "A) ...", "is_correct": false}},
        {{"option": "B) ...", "is_correct": true}},
        {{"option": "C) ...", "is_correct": false}},
        {{"option": "D) ...", "is_correct": false}}
      ],
      "explanation": "Why B is correct..."
    }},
    ...5 total
  ],
  "open_ended_questions": [
    {{
      "question": "Question text",
      "sample_answer": "Model answer...",
      "grading_criteria": "What to look for..."
    }},
    ...3 total
  ]
}}

IMPORTANT:
- Exactly 5 fill-in-the-blank questions
- Exactly 5 multiple choice questions (each with exactly 4 options, exactly 1 correct)
- Exactly 3 open-ended questions
- Word bank must contain all fill-in-the-blank answers"""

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
            worksheet = WorksheetOutput(**output_dict)
        except Exception as e:
            logger.error(f"Worksheet validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated worksheet failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Worksheet generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return worksheet, provider, model, generation_time_ms


# Global worksheet generator instance
worksheet_generator = WorksheetGenerator()
