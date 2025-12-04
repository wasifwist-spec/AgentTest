"""
Text rewriter module.
"""
import json
import logging
from typing import Dict, Any, Optional
from src.services.ai.orchestrator import ai_orchestrator
from src.schemas.text_rewriter import TextRewriterOutput

logger = logging.getLogger(__name__)


class TextRewriter:
    """Rewrites text based on custom criteria."""

    async def generate(
        self,
        original_text: str,
        rewrite_criteria: list[str],
        target_audience: str = None,
        preserve_meaning: bool = True,
        custom_title: str = None
    ) -> tuple[TextRewriterOutput, str, str, int]:
        """
        Rewrite text based on criteria.

        Args:
            original_text: Text to rewrite
            rewrite_criteria: List of criteria for rewriting
            target_audience: Target audience for the rewritten text
            preserve_meaning: Whether to preserve core meaning
            custom_title: Optional custom title

        Returns:
            Tuple of (rewriter_output, ai_provider, ai_model, generation_time_ms)
        """
        import time
        start_time = time.time()

        # Build criteria list
        criteria_list = "\n".join([f"- {criterion}" for criterion in rewrite_criteria])

        # Build audience information
        audience_info = f"\n\nTarget Audience: {target_audience}" if target_audience else ""

        # Build preservation instruction
        preservation_note = "\nIMPORTANT: Preserve the core meaning and key information from the original text." if preserve_meaning else ""

        system_prompt = """You are an expert editor and medical communication specialist.
Rewrite text to meet specific criteria while maintaining clarity and accuracy.
Your rewrites should:
- Address all specified criteria
- Maintain appropriate tone and style
- Be clear and well-organized
- Preserve medical accuracy
- Be suitable for the target audience"""

        user_prompt = f"""Rewrite the following text according to the specified criteria:

ORIGINAL TEXT:
{original_text}

REWRITE CRITERIA:
{criteria_list}
{audience_info}
{preservation_note}

Generate a complete rewrite following this exact JSON structure:
{{
  "title": "Rewritten Text: [Topic/Purpose]",
  "rewritten_text": "The complete rewritten text...",
  "summary_of_changes": "Overall summary of what changes were made and why...",
  "key_improvements": [
    "Key improvement 1",
    "Key improvement 2",
    ...2-8 improvements
  ],
  "section_comparisons": [
    {{
      "section_name": "Section/paragraph identifier",
      "original_excerpt": "Excerpt from original (1-2 sentences)",
      "rewritten_text": "Corresponding rewritten version",
      "changes_made": [
        "Change 1",
        "Change 2"
      ]
    }},
    ...3-5 comparison examples
  ]
}}

IMPORTANT:
- Apply ALL specified criteria
- Maintain medical accuracy
- Provide specific examples of changes in section_comparisons
- Be thorough in the rewrite
- Explain your improvements clearly"""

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
            rewritten = TextRewriterOutput(**output_dict)
        except Exception as e:
            logger.error(f"Text rewriter validation failed: {e}")
            logger.debug(f"Output data: {json.dumps(output_dict, indent=2)}")
            raise ValueError(f"Generated rewrite failed validation: {str(e)}")

        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)

        logger.info(f"Text rewritten successfully in {generation_time_ms}ms using {provider}/{model}")

        return rewritten, provider, model, generation_time_ms


# Global text rewriter instance
text_rewriter = TextRewriter()
