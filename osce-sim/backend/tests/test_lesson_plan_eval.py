"""
DeepEval evaluation tests for Lesson Plan Generator module.

Tests the quality, completeness, and pedagogical soundness of generated lesson plans.
"""
import pytest
import asyncio
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
    HallucinationMetric,
)
from src.services.modules.lesson_plan import lesson_plan_generator


@pytest.mark.asyncio
class TestLessonPlanQuality:
    """Test lesson plan generation quality using DeepEval metrics."""

    async def test_lesson_plan_topic_relevancy(self):
        """Test that lesson plan content is relevant to the input topic."""
        topic = "photosynthesis"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            custom_title=None,
            grade_level="8th grade",
            duration="45 minutes"
        )

        # Combine lesson content for relevancy check
        lesson_content = f"""
Title: {lesson_plan.title}
Learning Objectives: {', '.join(lesson_plan.learning_objectives)}
Key Concepts: {', '.join(lesson_plan.key_concepts)}
Opening: {lesson_plan.opening}
Lecture: {lesson_plan.lecture_content}
        """

        test_case = LLMTestCase(
            input=f"Create a lesson plan about {topic}",
            actual_output=lesson_content,
            retrieval_context=[topic]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_lesson_plan_structure_completeness(self):
        """Test that generated lesson plan has all required components."""
        topic = "cellular respiration"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Verify all required components exist and meet requirements
        assert 2 <= len(lesson_plan.learning_objectives) <= 5, "Should have 2-5 learning objectives"
        assert 3 <= len(lesson_plan.key_concepts) <= 8, "Should have 3-8 key concepts"
        assert len(lesson_plan.materials_needed) >= 1, "Should have at least 1 material"
        assert 2 <= len(lesson_plan.video_suggestions) <= 5, "Should have 2-5 video suggestions"
        assert 2 <= len(lesson_plan.student_engagement_activities) <= 4, "Should have 2-4 engagement activities"
        assert 2 <= len(lesson_plan.assessment_strategies) <= 4, "Should have 2-4 assessment strategies"
        assert 2 <= len(lesson_plan.differentiation_tips) <= 4, "Should have 2-4 differentiation tips"

        # Verify text fields are not empty
        assert len(lesson_plan.opening.strip()) > 50, "Opening should be substantial"
        assert len(lesson_plan.lecture_content.strip()) > 100, "Lecture content should be comprehensive"
        assert len(lesson_plan.guided_practice.strip()) > 50, "Guided practice should be detailed"
        assert len(lesson_plan.independent_practice.strip()) > 30, "Independent practice should be described"
        assert len(lesson_plan.closing.strip()) > 50, "Closing should be substantial"
        assert len(lesson_plan.homework.strip()) > 20, "Homework should be described"

    async def test_lesson_plan_detailed_input_faithfulness(self):
        """Test that lesson plan stays faithful to detailed input content."""
        detailed_content = """
Cardiac Cycle:
The cardiac cycle consists of systole (contraction) and diastole (relaxation).
During systole, the ventricles contract and pump blood out to the lungs and body.
During diastole, the heart relaxes and fills with blood from the atria.
The cardiac cycle is controlled by the SA node (pacemaker) which generates electrical impulses.
Heart sounds (lub-dub) correspond to valve closures during the cardiac cycle.
Blood pressure is measured as systolic/diastolic pressure.
"""
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=detailed_content,
            custom_title="Understanding the Cardiac Cycle",
            grade_level="Medical students",
            duration="60 minutes"
        )

        test_case = LLMTestCase(
            input="Create a lesson plan about the cardiac cycle",
            actual_output=lesson_plan.lecture_content,
            retrieval_context=[detailed_content]
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.7)
        assert_test(test_case, [faithfulness_metric])

    async def test_lesson_plan_learning_objectives_quality(self):
        """Test that learning objectives are clear and measurable."""
        topic = "Newton's laws of motion"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="10th grade",
            duration="50 minutes"
        )

        # Check that objectives contain action verbs (measurable outcomes)
        action_verbs = [
            'explain', 'describe', 'identify', 'analyze', 'apply', 'demonstrate',
            'calculate', 'compare', 'evaluate', 'create', 'understand', 'solve',
            'interpret', 'differentiate', 'classify', 'predict'
        ]

        objectives_text = ' '.join(lesson_plan.learning_objectives).lower()
        has_action_verb = any(verb in objectives_text for verb in action_verbs)

        assert has_action_verb, "Learning objectives should contain measurable action verbs"
        assert all(len(obj.strip()) > 10 for obj in lesson_plan.learning_objectives), \
            "Each learning objective should be substantial"

    async def test_lesson_plan_no_hallucination(self):
        """Test that lesson plan doesn't contain hallucinated information."""
        topic = "DNA replication"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="High school biology"
        )

        # Combine key educational content
        all_content = f"""
Learning Objectives: {' '.join(lesson_plan.learning_objectives)}
Key Concepts: {' '.join(lesson_plan.key_concepts)}
Lecture Content: {lesson_plan.lecture_content}
        """

        test_case = LLMTestCase(
            input=f"Create accurate educational content about {topic}",
            actual_output=all_content,
            context=[f"Educational content about {topic} for {lesson_plan.grade_level}"]
        )

        hallucination_metric = HallucinationMetric(threshold=0.7)
        assert_test(test_case, [hallucination_metric])

    async def test_lesson_plan_contextual_relevancy(self):
        """Test that lesson activities are contextually relevant to objectives."""
        topic = "climate change"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="11th grade"
        )

        # Check that activities align with learning objectives
        objectives_context = ' '.join(lesson_plan.learning_objectives)
        activities = f"""
Student Engagement Activities: {' '.join(lesson_plan.student_engagement_activities)}
Guided Practice: {lesson_plan.guided_practice}
Independent Practice: {lesson_plan.independent_practice}
        """

        test_case = LLMTestCase(
            input="Design activities that help students achieve the learning objectives",
            actual_output=activities,
            retrieval_context=[objectives_context, topic]
        )

        contextual_metric = ContextualRelevancyMetric(threshold=0.7)
        assert_test(test_case, [contextual_metric])

    async def test_lesson_plan_custom_parameters(self):
        """Test that custom parameters are respected."""
        topic = "fractions"
        custom_title = "Introduction to Fractions"
        grade_level = "4th grade"
        duration = "30 minutes"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            custom_title=custom_title,
            grade_level=grade_level,
            duration=duration
        )

        assert lesson_plan.title == custom_title, "Custom title should be used"
        assert lesson_plan.grade_level == grade_level, "Custom grade level should be used"
        assert lesson_plan.duration == duration, "Custom duration should be used"

    async def test_lesson_plan_generation_time(self):
        """Test that lesson plan generation completes in reasonable time."""
        topic = "the water cycle"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic
        )

        # Should complete in under 45 seconds (45000ms)
        assert gen_time < 45000, f"Generation took {gen_time}ms, should be under 45000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_lesson_plan_differentiation_quality(self):
        """Test that differentiation tips are practical and specific."""
        topic = "algebraic equations"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="7th grade"
        )

        # Check that differentiation tips are substantial
        for i, tip in enumerate(lesson_plan.differentiation_tips):
            assert len(tip.strip()) > 15, f"Differentiation tip {i+1} should be substantial"

        # Verify we have differentiation tips
        assert len(lesson_plan.differentiation_tips) > 0, "Should have differentiation tips"

    async def test_lesson_plan_assessment_alignment(self):
        """Test that assessment strategies align with learning objectives."""
        topic = "American Revolution"
        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="8th grade history"
        )

        # Create test case for alignment
        objectives_text = ' '.join(lesson_plan.learning_objectives)
        assessments_text = ' '.join(lesson_plan.assessment_strategies)

        test_case = LLMTestCase(
            input=f"Create assessments that measure these learning objectives: {objectives_text}",
            actual_output=assessments_text,
            retrieval_context=[objectives_text]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.6)
        assert_test(test_case, [relevancy_metric])


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
