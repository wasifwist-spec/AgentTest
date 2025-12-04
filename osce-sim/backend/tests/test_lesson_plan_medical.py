"""
Medical Accuracy Tests for Lesson Plan Generator.
"""
import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from src.services.modules.lesson_plan import lesson_plan_generator
from medical_metrics import (
    medical_accuracy_metric,
    clinical_reasoning_metric,
    medical_safety_metric,
    medical_education_quality_metric
)


@pytest.mark.asyncio
class TestLessonPlanMedicalAccuracy:
    """Medical accuracy tests for lesson plan generator."""

    async def test_pharmacology_medical_accuracy(self):
        """Test medical accuracy for pharmacology lesson."""
        topic = "anticoagulation therapy"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students"
        )

        content = f"""
Learning Objectives: {' '.join(lesson_plan.learning_objectives)}
Key Concepts: {' '.join(lesson_plan.key_concepts)}
Lecture Content: {lesson_plan.lecture_content}
        """

        test_case = LLMTestCase(
            input=f"Create medically accurate lesson about {topic}",
            actual_output=content
        )

        assert_test(test_case, [medical_accuracy_metric, medical_safety_metric, medical_education_quality_metric])

    async def test_clinical_reasoning_quality(self):
        """Test clinical reasoning in emergency medicine lesson."""
        topic = "sepsis recognition and management"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students"
        )

        content = f"{lesson_plan.lecture_content}\n\nGuided Practice: {lesson_plan.guided_practice}"

        test_case = LLMTestCase(
            input=f"Create lesson with sound clinical reasoning for {topic}",
            actual_output=content
        )

        assert_test(test_case, [clinical_reasoning_metric])


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
