"""
DeepEval evaluation tests for Rubric Generator module.

Tests the quality, clarity, and fairness of generated grading rubrics.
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
from src.services.modules.rubric import rubric_generator


@pytest.mark.asyncio
class TestRubricQuality:
    """Test rubric generation quality using DeepEval metrics."""

    async def test_rubric_assignment_relevancy(self):
        """Test that rubric criteria are relevant to the assignment."""
        assignment_desc = "Students will write a clinical case presentation analyzing a patient with chest pain, including differential diagnosis, diagnostic workup, and treatment plan."

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4,
            total_points=100
        )

        # Collect all criteria names and descriptions
        criteria_text = "\n".join([
            f"{c.criterion_name}: {c.levels[0].description}"
            for c in rubric.criteria
        ])

        test_case = LLMTestCase(
            input=f"Create grading criteria for: {assignment_desc}",
            actual_output=criteria_text,
            retrieval_context=[assignment_desc]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_rubric_structure_completeness(self):
        """Test that rubric has all required components with correct counts."""
        assignment_desc = "Research paper on evidence-based treatment of diabetes"
        num_criteria = 6
        num_levels = 4
        total_points = 100

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=num_criteria,
            num_levels=num_levels,
            total_points=total_points
        )

        # Verify structure
        assert len(rubric.criteria) == num_criteria, \
            f"Should have exactly {num_criteria} criteria, got {len(rubric.criteria)}"

        # Verify each criterion has correct number of levels
        for i, criterion in enumerate(rubric.criteria):
            assert len(criterion.levels) == num_levels, \
                f"Criterion {i+1} should have {num_levels} levels, got {len(criterion.levels)}"

            # Verify points decrease from highest to lowest
            for j in range(len(criterion.levels) - 1):
                assert criterion.levels[j].points >= criterion.levels[j+1].points, \
                    f"Criterion {i+1}: Points should decrease, level {j+1} has {criterion.levels[j].points}, level {j+2} has {criterion.levels[j+1].points}"

        # Verify total points
        assert rubric.total_points == total_points, f"Total points should be {total_points}"

        # Verify all required fields exist
        assert len(rubric.title.strip()) > 0, "Should have title"
        assert len(rubric.assignment_description.strip()) > 0, "Should have assignment description"
        assert len(rubric.grading_scale.strip()) > 0, "Should have grading scale"
        assert len(rubric.instructions.strip()) > 0, "Should have instructions"

    async def test_rubric_performance_level_descriptions(self):
        """Test that performance level descriptions are detailed and specific."""
        assignment_desc = "Oral case presentation to attending physician"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4
        )

        # Check that descriptions are substantial and differentiated
        for i, criterion in enumerate(rubric.criteria):
            for j, level in enumerate(criterion.levels):
                # Each description should be substantial (at least 20 characters)
                assert len(level.description.strip()) > 20, \
                    f"Criterion {i+1}, Level {j+1} description too short"

                # Level name should be present
                assert len(level.level_name.strip()) > 0, \
                    f"Criterion {i+1}, Level {j+1} missing level name"

    async def test_rubric_faithfulness_to_assignment(self):
        """Test that rubric stays faithful to the assignment description."""
        assignment_desc = """
Create a patient education handout about hypertension management.
The handout should explain what hypertension is, risk factors, lifestyle modifications,
medication adherence, and when to seek medical attention. Target audience is patients
with newly diagnosed hypertension at a 6th grade reading level.
"""

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4
        )

        # Criteria should reflect the key aspects of the assignment
        all_criteria = " ".join([c.criterion_name for c in rubric.criteria])

        test_case = LLMTestCase(
            input="Create grading criteria for the patient education handout assignment",
            actual_output=all_criteria,
            retrieval_context=[assignment_desc]
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.6)
        assert_test(test_case, [faithfulness_metric])

    async def test_rubric_criteria_contextual_relevancy(self):
        """Test that criteria are contextually relevant to assessment goals."""
        assignment_desc = "Physical examination skills demonstration on standardized patient"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4
        )

        # Get highest level descriptions for each criterion
        criteria_descriptions = "\n".join([
            f"{c.criterion_name}: {c.levels[0].description}"
            for c in rubric.criteria
        ])

        test_case = LLMTestCase(
            input=f"Define assessment criteria for: {assignment_desc}",
            actual_output=criteria_descriptions,
            retrieval_context=[assignment_desc]
        )

        contextual_metric = ContextualRelevancyMetric(threshold=0.7)
        assert_test(test_case, [contextual_metric])

    async def test_rubric_fairness_and_bias(self):
        """Test that rubric language is fair and unbiased."""
        assignment_desc = "Group project: Create a health education campaign"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4
        )

        # Combine all rubric text for bias check
        all_text = f"{rubric.title} {rubric.instructions} "
        for criterion in rubric.criteria:
            all_text += f"{criterion.criterion_name} "
            for level in criterion.levels:
                all_text += f"{level.description} "

        test_case = LLMTestCase(
            input="Create fair and unbiased grading criteria",
            actual_output=all_text
        )

        bias_metric = BiasMetric(threshold=0.7)
        assert_test(test_case, [bias_metric])

    async def test_rubric_points_distribution(self):
        """Test that points are appropriately distributed across criteria and levels."""
        assignment_desc = "Literature review on antibiotic resistance"
        num_criteria = 5
        total_points = 100

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=num_criteria,
            num_levels=4,
            total_points=total_points
        )

        # Calculate total possible points
        calculated_total = sum(c.weight for c in rubric.criteria)

        # Should be close to total_points (allow some rounding flexibility)
        assert abs(calculated_total - total_points) <= num_criteria, \
            f"Total weight ({calculated_total}) should be close to {total_points}"

        # Each criterion should have reasonable weight
        for criterion in rubric.criteria:
            assert criterion.weight > 0, f"Criterion '{criterion.criterion_name}' should have positive weight"
            assert criterion.weight <= total_points, \
                f"Criterion '{criterion.criterion_name}' weight exceeds total points"

    async def test_rubric_custom_title(self):
        """Test that custom title is respected."""
        assignment_desc = "Clinical skills assessment"
        custom_title = "OSCE Grading Rubric"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4,
            custom_title=custom_title
        )

        assert rubric.title == custom_title, "Custom title should be used"

    async def test_rubric_generation_time(self):
        """Test that rubric generation completes in reasonable time."""
        assignment_desc = "Final project presentation"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=6,
            num_levels=4
        )

        # Should complete in under 40 seconds (40000ms)
        assert gen_time < 40000, f"Generation took {gen_time}ms, should be under 40000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_rubric_with_different_configurations(self):
        """Test rubric generation with various criterion/level combinations."""
        assignment_desc = "Laboratory report"

        # Test with minimal configuration
        rubric1, _, _, _ = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=3,
            num_levels=3,
            total_points=50
        )

        assert len(rubric1.criteria) == 3, "Should have 3 criteria"
        assert all(len(c.levels) == 3 for c in rubric1.criteria), "Should have 3 levels per criterion"

        # Test with maximal configuration
        rubric2, _, _, _ = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=10,
            num_levels=6,
            total_points=200
        )

        assert len(rubric2.criteria) == 10, "Should have 10 criteria"
        assert all(len(c.levels) == 6 for c in rubric2.criteria), "Should have 6 levels per criterion"

    async def test_rubric_instructions_quality(self):
        """Test that instructions for instructors are helpful and clear."""
        assignment_desc = "Reflective essay on clinical experience"

        rubric, provider, model, gen_time = await rubric_generator.generate(
            assignment_description=assignment_desc,
            num_criteria=5,
            num_levels=4
        )

        # Instructions should be substantial
        assert len(rubric.instructions.strip()) > 50, "Instructions should be detailed"

        # Instructions should be relevant to using the rubric
        test_case = LLMTestCase(
            input="Provide instructions for instructors on how to use this grading rubric",
            actual_output=rubric.instructions,
            retrieval_context=[rubric.title, assignment_desc]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.6)
        assert_test(test_case, [relevancy_metric])


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
