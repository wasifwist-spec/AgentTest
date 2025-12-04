"""
Lesson plan generator module.
"""
import json
import logging
from typing import Dict, Any
from src.services.ai.orchestrator import ai_orchestrator
from src.services.research import research_service
from src.schemas.lesson_plan import LessonPlanOutput

logger = logging.getLogger(__name__)


class LessonPlanGenerator:
    """Generates comprehensive lesson plans for educators."""

    async def generate(
        self,
        topic_input: str,
        custom_title: str = None,
        grade_level: str = None,
        duration: str = None
    ) -> tuple[LessonPlanOutput, str, str, int]:
        """
        Generate a complete lesson plan.

        Args:
            topic_input: Topic name or detailed topic information
            custom_title: Optional custom lesson title
            grade_level: Optional grade level (e.g., "9th grade", "High School")
            duration: Optional lesson duration (e.g., "45 minutes", "1 hour")

        Returns:
            Tuple of (lesson_plan_output, ai_provider, ai_model, generation_time_ms)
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

        # Step 2: Generate lesson plan using AI
        system_prompt = """You are an expert educator creating comprehensive, engaging lesson plans.
Generate a detailed lesson plan that includes:
- Clear learning objectives (2-5)
- Key concepts to teach (3-8)
- Materials needed
- An engaging opening/hook
- Detailed lecture content
- Video suggestions (topics, not URLs)
- Student engagement activities during lecture
- Guided practice (group or individual)
- Independent practice
- A meaningful closing/summary
- Relevant homework assignment
- Assessment strategies
- Differentiation tips

The lesson plan should be pedagogically sound, age-appropriate, and designed to maximize student engagement and learning."""

        grade_info = f"Grade level: {grade_level}" if grade_level else "Determine appropriate grade level"
        duration_info = f"Lesson duration: {duration}" if duration else "Suggest appropriate duration"

        user_prompt = f"""Create a comprehensive lesson plan about the following topic:

{enriched_content}

{grade_info}
{duration_info}

Generate a complete lesson plan following this exact JSON structure:
{{
  "title": "Lesson title here",
  "grade_level": "Suggested grade level or age range",
  "duration": "Estimated lesson duration (e.g., '45 minutes', '1 hour')",
  "learning_objectives": [
    "Clear, measurable objective 1",
    "Clear, measurable objective 2",
    ...2-5 total
  ],
  "key_concepts": [
    "Key concept 1",
    "Key concept 2",
    ...3-8 total
  ],
  "materials_needed": [
    "Material 1",
    "Material 2",
    ...list all materials
  ],
  "opening": "2-3 paragraphs describing an engaging hook to capture student attention and introduce the topic...",
  "lecture_content": "Detailed lecture content with explanations, examples, and key points. Should be comprehensive and cover all key concepts...",
  "video_suggestions": [
    "Suggested video topic 1 (description, not URL)",
    "Suggested video topic 2",
    ...2-5 total
  ],
  "student_engagement_activities": [
    "Engagement activity 1 during lecture",
    "Engagement activity 2",
    ...2-4 total
  ],
  "guided_practice": "Detailed description of guided practice activity. Should include clear instructions for teacher and students, whether group or individual work...",
  "independent_practice": "Description of independent practice activity for students to apply their learning individually...",
  "closing": "2-3 paragraphs describing how to wrap up the lesson, review key concepts, and connect to future learning...",
  "homework": "Clear homework assignment description with specific tasks and expectations...",
  "assessment_strategies": [
    "Assessment strategy 1",
    "Assessment strategy 2",
    ...2-4 total
  ],
  "differentiation_tips": [
    "Differentiation tip 1 for diverse learners",
    "Differentiation tip 2",
    ...2-4 total
  ]
}}

IMPORTANT:
- 2-5 learning objectives
- 3-8 key concepts
- 2-5 video suggestions (topics/descriptions, not actual URLs)
- 2-4 student engagement activities
- 2-4 assessment strategies
- 2-4 differentiation tips
- Opening, lecture_content, guided_practice, independent_practice, closing, and homework should be detailed paragraphs"""

        # Generate with AI
        output_dict, provider, model = await ai_orchestrator.generate_structured_output(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=6000,
        )

        # Override fields if custom values provided
        if custom_title:
            output_dict["title"] = custom_title
        if grade_level:
            output_dict["grade_level"] = grade_level
        if duration:
            output_dict["duration"] = duration

        # Validate and parse output
        try:
            lesson_plan = LessonPlanOutput(**output_dict)
        except Exception as e:
            logger.error(f"Lesson plan validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated lesson plan failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Lesson plan generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return lesson_plan, provider, model, generation_time_ms


# Global lesson plan generator instance
lesson_plan_generator = LessonPlanGenerator()
