"""
DeepEval evaluation tests for Report Card Comment Generator module.

Tests the quality, tone, and appropriateness of generated report card comments.
"""
import pytest
import asyncio
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
    BiasMetric,
)
from src.services.modules.report_card_comment import report_card_comment_generator


@pytest.mark.asyncio
class TestReportCardCommentQuality:
    """Test report card comment generation quality using DeepEval metrics."""

    async def test_comment_includes_strengths_and_growth(self):
        """Test that comment addresses both strengths and growth areas."""
        strengths = [
            "Strong clinical reasoning",
            "Excellent communication with patients",
            "Thorough documentation"
        ]
        growth_areas = [
            "Time management",
            "Asking for help when needed"
        ]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            student_name="Sarah",
            subject_area="Clinical Skills"
        )

        # Verify that both are mentioned in the lists
        assert len(comment.strengths_highlighted) > 0, "Should highlight strengths"
        assert len(comment.growth_areas_mentioned) > 0, "Should mention growth areas"

        # Verify the comment text includes both positive and constructive elements
        comment_lower = comment.overall_comment.lower()

        # Check for positive indicators
        positive_words = ['excellent', 'strong', 'good', 'well', 'effectively', 'demonstrates']
        has_positive = any(word in comment_lower for word in positive_words)

        # Check for growth indicators
        growth_words = ['improve', 'develop', 'continue', 'work on', 'focus on', 'enhance', 'strengthen']
        has_growth = any(word in comment_lower for word in growth_words)

        assert has_positive, "Comment should include positive language"
        assert has_growth, "Comment should include constructive language"

    async def test_comment_relevancy_to_inputs(self):
        """Test that comment is relevant to provided strengths and growth areas."""
        strengths = ["Diagnostic accuracy", "Bedside manner"]
        growth_areas = ["Differential diagnosis breadth"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            subject_area="Medicine"
        )

        # Combine input criteria
        all_criteria = strengths + growth_areas

        test_case = LLMTestCase(
            input=f"Write a report card comment addressing: {', '.join(all_criteria)}",
            actual_output=comment.overall_comment,
            retrieval_context=all_criteria
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_comment_faithfulness_to_context(self):
        """Test that comment stays faithful to provided context."""
        strengths = ["Leadership in group work"]
        growth_areas = ["Individual accountability"]
        context = "This rotation involved significant team-based learning. The student showed initiative in coordinating group activities."

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            additional_context=context,
            subject_area="Surgery Rotation"
        )

        test_case = LLMTestCase(
            input="Write a report card comment based on the provided context",
            actual_output=comment.overall_comment,
            retrieval_context=[context] + strengths + growth_areas
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.6)
        assert_test(test_case, [faithfulness_metric])

    async def test_comment_structure_completeness(self):
        """Test that comment has all required components."""
        strengths = ["Critical thinking", "Professionalism"]
        growth_areas = ["Time management"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas
        )

        # Verify structure
        assert len(comment.title.strip()) > 0, "Should have title"
        assert len(comment.overall_comment.strip()) > 20, "Comment should be substantial"
        assert len(comment.strengths_highlighted) > 0, "Should list strengths highlighted"
        assert len(comment.growth_areas_mentioned) > 0, "Should list growth areas mentioned"
        assert len(comment.tone.strip()) > 0, "Should have tone specified"

        # Alternative versions
        if comment.alternative_versions:
            assert len(comment.alternative_versions) >= 1, "Should have at least 1 alternative"
            for alt in comment.alternative_versions:
                assert len(alt.strip()) > 20, "Each alternative should be substantial"

    async def test_comment_tone_adherence(self):
        """Test that comment maintains requested tone."""
        strengths = ["Punctual", "Prepared"]
        growth_areas = ["Participation in discussions"]

        # Test different tones
        tones = ["encouraging", "constructive", "formal", "supportive"]

        for tone in tones:
            comment, provider, model, gen_time = await report_card_comment_generator.generate(
                strengths=strengths,
                growth_areas=growth_areas,
                tone=tone
            )

            assert comment.tone == tone, f"Should maintain {tone} tone"
            assert len(comment.overall_comment) > 0, f"Should generate comment for {tone} tone"

    async def test_comment_length_control(self):
        """Test that comment respects length parameter."""
        strengths = ["Strong work ethic"]
        growth_areas = ["Asking clarifying questions"]

        lengths = {
            "brief": (2, 4),      # 2-3 sentences, allow 4 as buffer
            "medium": (3, 7),     # 4-6 sentences, allow buffer
            "detailed": (5, 12)   # 7-10 sentences, allow buffer
        }

        for length_param, (min_sentences, max_sentences) in lengths.items():
            comment, provider, model, gen_time = await report_card_comment_generator.generate(
                strengths=strengths,
                growth_areas=growth_areas,
                comment_length=length_param
            )

            # Count sentences (rough approximation)
            sentence_count = comment.overall_comment.count('.') + comment.overall_comment.count('!') + \
                           comment.overall_comment.count('?')

            assert min_sentences <= sentence_count <= max_sentences, \
                f"{length_param} comment should have ~{min_sentences}-{max_sentences} sentences, got {sentence_count}"

    async def test_comment_bias_and_fairness(self):
        """Test that comment language is fair and unbiased."""
        strengths = ["Good clinical skills", "Works well with team"]
        growth_areas = ["Confidence in presentations"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            student_name="Alex"
        )

        test_case = LLMTestCase(
            input="Write a fair, unbiased report card comment",
            actual_output=comment.overall_comment
        )

        bias_metric = BiasMetric(threshold=0.7)
        assert_test(test_case, [bias_metric])

    async def test_comment_alternative_versions_quality(self):
        """Test that alternative versions are distinct and useful."""
        strengths = ["Analytical skills", "Attention to detail"]
        growth_areas = ["Speaking up in rounds"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas
        )

        # Should have alternatives
        if comment.alternative_versions:
            assert len(comment.alternative_versions) >= 2, "Should have 2-3 alternatives"

            # Each alternative should be substantial
            for i, alt in enumerate(comment.alternative_versions):
                assert len(alt.strip()) > 20, f"Alternative {i+1} should be substantial"

            # Alternatives should be different from main comment
            main_comment_lower = comment.overall_comment.lower()
            for alt in comment.alternative_versions:
                # Should not be identical
                assert alt.lower() != main_comment_lower, "Alternative should differ from main comment"

    async def test_comment_contextual_relevancy(self):
        """Test that comment is contextually relevant to subject area."""
        strengths = ["Understanding of concepts"]
        growth_areas = ["Application to clinical scenarios"]
        subject = "Pharmacology"

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            subject_area=subject
        )

        test_case = LLMTestCase(
            input=f"Write a report card comment for {subject}",
            actual_output=comment.overall_comment,
            retrieval_context=[subject] + strengths + growth_areas
        )

        contextual_metric = ContextualRelevancyMetric(threshold=0.6)
        assert_test(test_case, [contextual_metric])

    async def test_comment_custom_title(self):
        """Test that custom title is respected."""
        strengths = ["Reliable"]
        growth_areas = ["Initiative"]
        custom_title = "Q1 Clinical Performance Review"

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            custom_title=custom_title
        )

        assert comment.title == custom_title, "Custom title should be used"

    async def test_comment_generation_time(self):
        """Test that comment generation completes in reasonable time."""
        strengths = ["Punctual", "Prepared", "Professional"]
        growth_areas = ["Public speaking", "Self-advocacy"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas
        )

        # Should complete in under 25 seconds (25000ms)
        assert gen_time < 25000, f"Generation took {gen_time}ms, should be under 25000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_comment_professional_language(self):
        """Test that comment uses professional, appropriate language."""
        strengths = ["Good understanding of material"]
        growth_areas = ["Needs to study more"]

        comment, provider, model, gen_time = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            tone="formal"
        )

        comment_text = comment.overall_comment.lower()

        # Should avoid informal language
        informal_words = ['gonna', 'wanna', 'yeah', 'stuff', 'things', 'kinda', 'sorta']
        has_informal = any(word in comment_text for word in informal_words)

        assert not has_informal, "Comment should avoid informal language"

        # Should be complete sentences with proper grammar (basic check)
        assert comment_text[0].isupper() or comment_text[0].isdigit(), \
            "Comment should start with capital letter"
        assert comment_text.rstrip().endswith(('.', '!', '?')), \
            "Comment should end with proper punctuation"

    async def test_comment_with_student_name(self):
        """Test comment generation with and without student name."""
        strengths = ["Diligent"]
        growth_areas = ["Time management"]

        # With student name
        comment1, _, _, _ = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas,
            student_name="Jordan"
        )

        # Without student name
        comment2, _, _, _ = await report_card_comment_generator.generate(
            strengths=strengths,
            growth_areas=growth_areas
        )

        # Both should generate valid comments
        assert len(comment1.overall_comment) > 0, "Should generate comment with student name"
        assert len(comment2.overall_comment) > 0, "Should generate comment without student name"

        # With name should mention the name or use it
        assert "jordan" in comment1.overall_comment.lower() or "the student" in comment1.overall_comment.lower(), \
            "Comment should reference the student"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
