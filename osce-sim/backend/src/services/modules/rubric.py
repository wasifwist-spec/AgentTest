"""
Rubric generator module.
"""
import json
import logging
from typing import Dict, Any
from src.services.ai.orchestrator import ai_orchestrator
from src.schemas.rubric import RubricOutput

logger = logging.getLogger(__name__)


class RubricGenerator:
    """Generates grading rubrics for assignments."""

    async def generate(
        self,
        assignment_description: str,
        num_criteria: int = 5,
        num_levels: int = 4,
        total_points: int = 100,
        custom_title: str = None
    ) -> tuple[RubricOutput, str, str, int]:
        """
        Generate a grading rubric.

        Args:
            assignment_description: Description of the assignment
            num_criteria: Number of criteria (3-10)
            num_levels: Number of performance levels (3-6)
            total_points: Total possible points
            custom_title: Optional custom title

        Returns:
            Tuple of (rubric_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Calculate points per criterion
        points_per_criterion = total_points // num_criteria

        # Determine level names based on num_levels
        if num_levels == 3:
            level_names = ["Proficient", "Developing", "Beginning"]
        elif num_levels == 4:
            level_names = ["Excellent", "Proficient", "Developing", "Beginning"]
        elif num_levels == 5:
            level_names = ["Exemplary", "Excellent", "Proficient", "Developing", "Beginning"]
        else:  # 6
            level_names = ["Exemplary", "Excellent", "Proficient", "Developing", "Emerging", "Beginning"]

        system_prompt = """You are an expert medical educator creating assessment rubrics.
Generate a clear, comprehensive rubric that:
- Defines specific, measurable criteria
- Provides detailed descriptions for each performance level
- Uses consistent language and structure
- Helps both instructors and students understand expectations
- Is appropriate for medical education context

The rubric should be fair, objective, and educationally sound."""

        user_prompt = f"""Create a grading rubric for the following assignment:

{assignment_description}

Generate a rubric with:
- {num_criteria} criteria
- {num_levels} performance levels per criterion
- Total of {total_points} points

Performance levels (from highest to lowest):
{', '.join(level_names)}

Generate the rubric following this exact JSON structure:
{{
  "title": "Rubric for [Assignment Name]",
  "assignment_description": "Brief description of what is being assessed",
  "criteria": [
    {{
      "criterion_name": "Criterion name",
      "weight": {points_per_criterion},
      "levels": [
        {{
          "level_name": "{level_names[0]}",
          "points": {points_per_criterion},
          "description": "Detailed description of performance at this level..."
        }},
        {{
          "level_name": "{level_names[1]}",
          "points": {points_per_criterion * 3 // 4},
          "description": "Detailed description..."
        }},
        ...{num_levels} levels total
      ]
    }},
    ...{num_criteria} criteria total
  ],
  "total_points": {total_points},
  "grading_scale": "A: 90-100 points (Excellent), B: 80-89 points (Good)...",
  "instructions": "Instructions for instructors on how to use this rubric effectively..."
}}

IMPORTANT:
- Create exactly {num_criteria} criteria
- Each criterion must have exactly {num_levels} performance levels
- Points should decrease from highest to lowest level
- Total points across all criteria should sum to {total_points}
- Descriptions should be specific and observable
- Use medical education context where appropriate"""

        # Generate with AI
        output_dict, provider, model = await ai_orchestrator.generate_structured_output(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=5000,
        )

        # Override title if custom title provided
        if custom_title:
            output_dict["title"] = custom_title

        # Validate and parse output
        try:
            rubric = RubricOutput(**output_dict)
        except Exception as e:
            logger.error(f"Rubric validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated rubric failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Rubric generated successfully in {generation_time_ms}ms using {provider}/{model}")

        return rubric, provider, model, generation_time_ms


# Global rubric generator instance
rubric_generator = RubricGenerator()
