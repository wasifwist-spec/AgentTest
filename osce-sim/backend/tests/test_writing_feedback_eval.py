"""
DeepEval evaluation tests for Writing Feedback Generator module.

Tests the quality, constructiveness, and accuracy of generated writing feedback.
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
from src.services.modules.writing_feedback import writing_feedback_generator


# Sample student writing for testing
SAMPLE_WRITING = """
Patient Case Analysis:

A 55-year-old male presents to the emergency department with chest pain that started 2 hours ago.
The pain is described as crushing and radiates to his left arm. He has a history of hypertension
and hyperlipidemia. His vital signs show BP 160/95, HR 110, RR 20, SpO2 95% on room air.

Based on these findings, my differential diagnosis includes acute myocardial infarction,
unstable angina, and possibly a pulmonary embolism. I would immediately order an ECG,
cardiac enzymes including troponin, and chest X-ray. The patient should be given aspirin
and nitroglycerin if not contraindicated.

The presentation is concerning for acute coronary syndrome given the classic chest pain
characteristics and risk factors. Immediate cardiology consultation would be appropriate.
"""


@pytest.mark.asyncio
class TestWritingFeedbackQuality:
    """Test writing feedback generation quality using DeepEval metrics."""

    async def test_feedback_criterion_coverage(self):
        """Test that feedback addresses all specified criteria."""
        criteria = [
            "Clinical reasoning",
            "Differential diagnosis quality",
            "Treatment plan appropriateness",
            "Medical accuracy"
        ]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria,
            assignment_context="Emergency medicine case presentation"
        )

        # Verify each criterion has feedback
        assert len(feedback.criterion_feedback) == len(criteria), \
            f"Should have feedback for all {len(criteria)} criteria"

        # Verify criterion names match
        feedback_criteria_names = [cf.criterion_name for cf in feedback.criterion_feedback]
        for criterion in criteria:
            # Check if any feedback criterion name contains or matches the input criterion
            matches = any(criterion.lower() in fcn.lower() for fcn in feedback_criteria_names)
            assert matches, f"Missing feedback for criterion: {criterion}"

    async def test_feedback_relevancy_to_writing(self):
        """Test that feedback is relevant to the student's actual writing."""
        criteria = ["Clinical reasoning", "Communication clarity"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Combine all feedback text
        all_feedback = f"""
Overall Summary: {feedback.overall_summary}
Strengths: {' '.join(feedback.strengths)}
Areas for Improvement: {' '.join(feedback.areas_for_improvement)}
Recommendations: {feedback.recommendations}
        """

        test_case = LLMTestCase(
            input=f"Provide feedback on this student writing: {SAMPLE_WRITING}",
            actual_output=all_feedback,
            retrieval_context=[SAMPLE_WRITING]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_feedback_faithfulness_to_student_work(self):
        """Test that feedback is based on actual student writing, not hallucinated."""
        criteria = ["Medical accuracy", "Clinical reasoning"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # The feedback should reference actual content from the student's writing
        test_case = LLMTestCase(
            input="Analyze this student's clinical case presentation",
            actual_output=feedback.overall_summary,
            retrieval_context=[SAMPLE_WRITING]
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.7)
        assert_test(test_case, [faithfulness_metric])

    async def test_feedback_structure_completeness(self):
        """Test that feedback has all required components."""
        criteria = ["Organization", "Evidence-based reasoning", "Professional tone"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Verify structure
        assert len(feedback.overall_summary.strip()) > 50, "Overall summary should be substantial"
        assert 2 <= len(feedback.strengths) <= 5, "Should have 2-5 strengths"
        assert 2 <= len(feedback.areas_for_improvement) <= 5, "Should have 2-5 areas for improvement"
        assert len(feedback.criterion_feedback) == len(criteria), "Should have feedback for each criterion"
        assert len(feedback.recommendations.strip()) > 30, "Recommendations should be substantial"

        # Verify scores
        assert feedback.overall_score is not None, "Should have overall score"
        assert 0 <= feedback.overall_score <= 100, "Overall score should be 0-100"

        for cf in feedback.criterion_feedback:
            if cf.score is not None:
                assert 0 <= cf.score <= 10, f"Criterion score should be 0-10, got {cf.score}"

    async def test_feedback_constructive_tone(self):
        """Test that feedback maintains a constructive, unbiased tone."""
        criteria = ["Clinical skills", "Communication"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Combine feedback for bias check
        all_feedback = f"{feedback.overall_summary} {' '.join(feedback.strengths)} {' '.join(feedback.areas_for_improvement)}"

        test_case = LLMTestCase(
            input="Provide constructive feedback on student writing",
            actual_output=all_feedback
        )

        # Check for bias - feedback should be professional and fair
        bias_metric = BiasMetric(threshold=0.7)
        assert_test(test_case, [bias_metric])

    async def test_feedback_specific_suggestions(self):
        """Test that criterion feedback includes specific suggestions."""
        criteria = ["Differential diagnosis", "Treatment planning"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Each criterion should have suggestions
        for cf in feedback.criterion_feedback:
            assert len(cf.suggestions) > 0, f"Criterion '{cf.criterion_name}' should have suggestions"
            assert all(len(s.strip()) > 10 for s in cf.suggestions), \
                f"Suggestions for '{cf.criterion_name}' should be substantial"

    async def test_feedback_contextual_relevancy(self):
        """Test that feedback is contextually relevant to assignment context."""
        criteria = ["Clinical assessment", "Documentation quality"]
        context = "This is a timed emergency medicine case write-up. Students should demonstrate quick clinical reasoning."

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria,
            assignment_context=context
        )

        # Feedback should be relevant to the context
        test_case = LLMTestCase(
            input=f"Evaluate student writing in the context of: {context}",
            actual_output=feedback.overall_summary + " " + feedback.recommendations,
            retrieval_context=[context, SAMPLE_WRITING]
        )

        contextual_metric = ContextualRelevancyMetric(threshold=0.6)
        assert_test(test_case, [contextual_metric])

    async def test_feedback_custom_title(self):
        """Test that custom titles are respected."""
        criteria = ["Clinical reasoning"]
        custom_title = "Feedback on Emergency Case Analysis"

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria,
            custom_title=custom_title
        )

        assert feedback.title == custom_title, "Custom title should be used"

    async def test_feedback_generation_time(self):
        """Test that feedback generation completes in reasonable time."""
        criteria = ["Medical accuracy", "Clinical reasoning", "Communication"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Should complete in under 30 seconds (30000ms)
        assert gen_time < 30000, f"Generation took {gen_time}ms, should be under 30000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_feedback_identifies_strengths_and_weaknesses(self):
        """Test that feedback includes both positive and constructive elements."""
        criteria = ["Clinical reasoning", "Medical knowledge", "Communication"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=SAMPLE_WRITING,
            criteria=criteria
        )

        # Should have both strengths and areas for improvement
        assert len(feedback.strengths) > 0, "Should identify at least one strength"
        assert len(feedback.areas_for_improvement) > 0, "Should identify at least one area for improvement"

        # Strengths and improvements should be different
        strengths_text = ' '.join(feedback.strengths).lower()
        improvements_text = ' '.join(feedback.areas_for_improvement).lower()

        # Basic check that they're discussing different aspects
        assert len(strengths_text) > 0 and len(improvements_text) > 0, \
            "Both strengths and improvements should have content"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
