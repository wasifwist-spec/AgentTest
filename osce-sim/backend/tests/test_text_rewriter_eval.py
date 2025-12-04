"""
DeepEval evaluation tests for Text Rewriter module.

Tests the quality, accuracy, and effectiveness of text rewriting.
"""
import pytest
import asyncio
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
)
from src.services.modules.text_rewriter import text_rewriter


# Sample text for rewriting tests
SAMPLE_ORIGINAL_TEXT = """
The patient presented with acute onset chest pain. The pain was substernal in location and radiated to the left upper extremity.
The patient described the pain as crushing in nature. The patient's vital signs showed elevated blood pressure at 165/98 mmHg
and heart rate of 105 beats per minute. EKG was obtained which showed ST segment elevation in leads II, III, and aVF.
Cardiac biomarkers including troponin were elevated at 2.5 ng/mL. The patient was diagnosed with inferior wall STEMI.
Immediate cardiology consultation was obtained and the patient was taken to the catheterization laboratory for intervention.
"""


@pytest.mark.asyncio
class TestTextRewriterQuality:
    """Test text rewriter quality using DeepEval metrics."""

    async def test_rewriter_criteria_adherence(self):
        """Test that rewritten text addresses specified criteria."""
        criteria = ["More concise", "Active voice", "Patient-friendly language"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            preserve_meaning=True
        )

        # The summary should explain how criteria were addressed
        test_case = LLMTestCase(
            input=f"Rewrite text to be: {', '.join(criteria)}",
            actual_output=rewritten.summary_of_changes,
            retrieval_context=criteria
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.6)
        assert_test(test_case, [relevancy_metric])

    async def test_rewriter_meaning_preservation(self):
        """Test that rewritten text preserves core meaning when requested."""
        criteria = ["Simpler language", "Shorter sentences"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            preserve_meaning=True
        )

        # Rewritten text should be faithful to original meaning
        test_case = LLMTestCase(
            input="Rewrite while preserving core meaning and key information",
            actual_output=rewritten.rewritten_text,
            retrieval_context=[SAMPLE_ORIGINAL_TEXT]
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.7)
        assert_test(test_case, [faithfulness_metric])

    async def test_rewriter_structure_completeness(self):
        """Test that rewrite output has all required components."""
        criteria = ["Professional tone", "Add medical terminology"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria
        )

        # Verify structure
        assert len(rewritten.title.strip()) > 0, "Should have title"
        assert len(rewritten.rewritten_text.strip()) > 50, "Rewritten text should be substantial"
        assert len(rewritten.summary_of_changes.strip()) > 30, "Summary should be detailed"
        assert 2 <= len(rewritten.key_improvements) <= 8, "Should have 2-8 key improvements"

        # Verify section comparisons if present
        if rewritten.section_comparisons:
            assert 1 <= len(rewritten.section_comparisons) <= 10, "Should have 1-10 section comparisons"
            for comp in rewritten.section_comparisons:
                assert len(comp.section_name.strip()) > 0, "Section should have name"
                assert len(comp.original_excerpt.strip()) > 0, "Should have original excerpt"
                assert len(comp.rewritten_text.strip()) > 0, "Should have rewritten version"
                assert len(comp.changes_made) > 0, "Should list changes made"

    async def test_rewriter_target_audience_adaptation(self):
        """Test that rewrite adapts to target audience."""
        criteria = ["Appropriate for audience"]
        target_audience = "High school students"

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            target_audience=target_audience,
            preserve_meaning=True
        )

        # Rewritten text should be contextually appropriate for target audience
        test_case = LLMTestCase(
            input=f"Rewrite medical text for {target_audience}",
            actual_output=rewritten.rewritten_text,
            retrieval_context=[target_audience, "medical information about chest pain"]
        )

        contextual_metric = ContextualRelevancyMetric(threshold=0.6)
        assert_test(test_case, [contextual_metric])

    async def test_rewriter_key_improvements_relevancy(self):
        """Test that key improvements are relevant to the rewrite criteria."""
        criteria = ["More formal", "Add citations", "Expand explanations"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria
        )

        improvements_text = " ".join(rewritten.key_improvements)

        test_case = LLMTestCase(
            input=f"List key improvements when rewriting to be: {', '.join(criteria)}",
            actual_output=improvements_text,
            retrieval_context=criteria
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.6)
        assert_test(test_case, [relevancy_metric])

    async def test_rewriter_section_comparisons_accuracy(self):
        """Test that section comparisons accurately reflect changes."""
        criteria = ["More descriptive", "Add context"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria
        )

        # If section comparisons exist, verify they're based on original text
        if rewritten.section_comparisons and len(rewritten.section_comparisons) > 0:
            first_comparison = rewritten.section_comparisons[0]

            test_case = LLMTestCase(
                input="Show the rewritten version of this text excerpt",
                actual_output=first_comparison.rewritten_text,
                retrieval_context=[first_comparison.original_excerpt, SAMPLE_ORIGINAL_TEXT]
            )

            faithfulness_metric = FaithfulnessMetric(threshold=0.5)
            assert_test(test_case, [faithfulness_metric])

    async def test_rewriter_changes_explanation(self):
        """Test that changes are clearly explained."""
        criteria = ["Remove medical jargon", "Shorter"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            target_audience="General public"
        )

        # Summary should explain what changed and why
        assert len(rewritten.summary_of_changes.strip()) > 30, \
            "Summary of changes should be substantial"

        # Key improvements should be clear
        for improvement in rewritten.key_improvements:
            assert len(improvement.strip()) > 10, "Each improvement should be descriptive"

    async def test_rewriter_custom_title(self):
        """Test that custom title is respected."""
        criteria = ["Professional tone"]
        custom_title = "Revised Clinical Case Note"

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            custom_title=custom_title
        )

        assert rewritten.title == custom_title, "Custom title should be used"

    async def test_rewriter_generation_time(self):
        """Test that rewriting completes in reasonable time."""
        criteria = ["More professional", "Better organized"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria
        )

        # Should complete in under 45 seconds (45000ms)
        assert gen_time < 45000, f"Generation took {gen_time}ms, should be under 45000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_rewriter_multiple_criteria(self):
        """Test rewriting with multiple complex criteria."""
        criteria = [
            "Convert to bullet points",
            "Add subheadings",
            "More formal academic tone",
            "Include clinical reasoning"
        ]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            preserve_meaning=True
        )

        # Should address all criteria
        assert len(rewritten.rewritten_text) > 0, "Should produce rewritten text"
        assert len(rewritten.key_improvements) >= 2, "Should list improvements"

        # Check that improvements mention the criteria
        improvements_text = " ".join(rewritten.key_improvements).lower()
        # At least some criteria should be reflected in improvements
        assert any(keyword in improvements_text for keyword in ["bullet", "formal", "heading", "reasoning"]), \
            "Improvements should reference some of the criteria"

    async def test_rewriter_preserve_vs_not_preserve_meaning(self):
        """Test behavior with and without meaning preservation."""
        criteria = ["Completely different perspective"]

        # With meaning preservation
        rewritten1, _, _, _ = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            preserve_meaning=True
        )

        # Without meaning preservation
        rewritten2, _, _, _ = await text_rewriter.generate(
            original_text=SAMPLE_ORIGINAL_TEXT,
            rewrite_criteria=criteria,
            preserve_meaning=False
        )

        # Both should produce valid output
        assert len(rewritten1.rewritten_text) > 0, "Should produce rewritten text (preserve=True)"
        assert len(rewritten2.rewritten_text) > 0, "Should produce rewritten text (preserve=False)"

        # Both should have summaries explaining the approach
        assert len(rewritten1.summary_of_changes) > 0, "Should have summary (preserve=True)"
        assert len(rewritten2.summary_of_changes) > 0, "Should have summary (preserve=False)"

    async def test_rewriter_content_expansion(self):
        """Test rewriting that expands on content."""
        short_text = "Patient has diabetes. Needs medication adjustment."
        criteria = ["More detailed", "Add clinical context", "Expand explanations"]

        rewritten, provider, model, gen_time = await text_rewriter.generate(
            original_text=short_text,
            rewrite_criteria=criteria
        )

        # Rewritten text should be longer than original
        assert len(rewritten.rewritten_text) > len(short_text), \
            "Expanded text should be longer than original"

        # Should explain the expansion
        assert "expand" in rewritten.summary_of_changes.lower() or \
               "detail" in rewritten.summary_of_changes.lower() or \
               "add" in rewritten.summary_of_changes.lower(), \
            "Summary should mention expansion/addition of content"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
