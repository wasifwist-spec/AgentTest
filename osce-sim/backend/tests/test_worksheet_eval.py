"""
DeepEval evaluation tests for Worksheet Generator module.

Tests the quality, relevance, and accuracy of generated worksheets using DeepEval metrics.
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
from src.services.modules.worksheet import worksheet_generator


@pytest.mark.asyncio
class TestWorksheetQuality:
    """Test worksheet generation quality using DeepEval metrics."""

    async def test_worksheet_topic_only_relevancy(self):
        """Test that worksheet content is relevant to the input topic."""
        # Generate worksheet with topic-only input
        topic = "cystic fibrosis"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Prepare test case for relevancy check
        test_case = LLMTestCase(
            input=f"Generate a medical worksheet about {topic}",
            actual_output=f"""
Title: {worksheet.title}

Overview: {worksheet.topic_overview}

Fill-in-blank questions:
{chr(10).join([f"{i+1}. {q.question}" for i, q in enumerate(worksheet.fill_in_blank_questions)])}

Multiple choice questions:
{chr(10).join([f"{i+1}. {q.question}" for i, q in enumerate(worksheet.multiple_choice_questions)])}

Open-ended questions:
{chr(10).join([f"{i+1}. {q.question}" for i, q in enumerate(worksheet.open_ended_questions)])}
            """,
            retrieval_context=[topic]
        )

        # Test answer relevancy - ensures the worksheet is relevant to the topic
        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_worksheet_structure_completeness(self):
        """Test that generated worksheet has all required components."""
        topic = "hypertension management"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Verify structure
        assert len(worksheet.fill_in_blank_questions) == 5, "Should have exactly 5 fill-in-blank questions"
        assert len(worksheet.multiple_choice_questions) == 5, "Should have exactly 5 multiple choice questions"
        assert len(worksheet.open_ended_questions) == 3, "Should have exactly 3 open-ended questions"
        assert len(worksheet.word_bank) >= 5, "Word bank should have at least 5 words"

        # Verify each MCQ has exactly 4 options and exactly 1 correct answer
        for i, mcq in enumerate(worksheet.multiple_choice_questions):
            assert len(mcq.options) == 4, f"MCQ {i+1} should have exactly 4 options"
            correct_count = sum(1 for opt in mcq.options if opt.is_correct)
            assert correct_count == 1, f"MCQ {i+1} should have exactly 1 correct answer, found {correct_count}"

        # Verify fill-in-blank answers are in word bank
        for fib in worksheet.fill_in_blank_questions:
            assert fib.answer in worksheet.word_bank, f"Answer '{fib.answer}' should be in word bank"

    async def test_worksheet_detailed_input_faithfulness(self):
        """Test that worksheet stays faithful to detailed input content."""
        detailed_content = """
Diabetes Mellitus Type 2:
Type 2 diabetes is characterized by insulin resistance and relative insulin deficiency.
Risk factors include obesity, sedentary lifestyle, family history, and age over 45.
Management includes lifestyle modifications (diet and exercise), oral medications like metformin, and insulin if needed.
Complications include retinopathy, nephropathy, neuropathy, and cardiovascular disease.
HbA1c target is typically below 7% for most patients.
"""
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=detailed_content,
            custom_title="Type 2 Diabetes Worksheet"
        )

        # Create test case for faithfulness
        test_case = LLMTestCase(
            input="Generate a worksheet about Type 2 Diabetes",
            actual_output=worksheet.topic_overview,
            retrieval_context=[detailed_content]
        )

        # Test faithfulness - ensures content is based on provided information
        faithfulness_metric = FaithfulnessMetric(threshold=0.7)
        assert_test(test_case, [faithfulness_metric])

    async def test_worksheet_no_hallucination(self):
        """Test that worksheet doesn't contain hallucinated medical information."""
        topic = "pneumonia treatment"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Combine all questions and answers
        all_content = f"""
Topic Overview: {worksheet.topic_overview}

Questions and Answers:
"""
        for q in worksheet.fill_in_blank_questions:
            all_content += f"Q: {q.question} A: {q.answer}\n"

        for q in worksheet.multiple_choice_questions:
            all_content += f"Q: {q.question} Correct: {next(opt.option for opt in q.options if opt.is_correct)}\n"

        for q in worksheet.open_ended_questions:
            all_content += f"Q: {q.question} Sample Answer: {q.sample_answer}\n"

        # Create test case for hallucination check
        test_case = LLMTestCase(
            input=f"Create medically accurate content about {topic}",
            actual_output=all_content,
            context=[f"Medical education content about {topic}"]
        )

        # Test for hallucination - should not contain made-up facts
        hallucination_metric = HallucinationMetric(threshold=0.7)
        assert_test(test_case, [hallucination_metric])

    async def test_worksheet_contextual_relevancy(self):
        """Test that the worksheet content is contextually relevant."""
        topic_input = "asthma exacerbation"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic_input,
            custom_title=None
        )

        # Test that questions are contextually relevant to the topic
        all_questions = []
        all_questions.extend([q.question for q in worksheet.fill_in_blank_questions])
        all_questions.extend([q.question for q in worksheet.multiple_choice_questions])
        all_questions.extend([q.question for q in worksheet.open_ended_questions])

        combined_questions = "\n".join(all_questions)

        test_case = LLMTestCase(
            input=f"Generate questions about {topic_input}",
            actual_output=combined_questions,
            retrieval_context=[
                topic_input,
                worksheet.topic_overview
            ]
        )

        # Test contextual relevancy
        contextual_metric = ContextualRelevancyMetric(threshold=0.7)
        assert_test(test_case, [contextual_metric])

    async def test_worksheet_custom_title(self):
        """Test that custom titles are respected."""
        topic = "diabetes"
        custom_title = "Introduction to Diabetes Management"

        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=custom_title
        )

        assert worksheet.title == custom_title, "Custom title should be used"

    async def test_worksheet_generation_time(self):
        """Test that worksheet generation completes in reasonable time."""
        topic = "heart failure"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Should complete in under 30 seconds (30000ms)
        assert gen_time < 30000, f"Generation took {gen_time}ms, should be under 30000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_worksheet_answer_key_completeness(self):
        """Test that all questions have answers/explanations."""
        topic = "sepsis"
        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Verify all fill-in-blank have answers
        for i, q in enumerate(worksheet.fill_in_blank_questions):
            assert q.answer, f"Fill-in-blank question {i+1} missing answer"
            assert len(q.answer.strip()) > 0, f"Fill-in-blank question {i+1} has empty answer"

        # Verify all MCQ have explanations
        for i, q in enumerate(worksheet.multiple_choice_questions):
            assert q.explanation, f"MCQ {i+1} missing explanation"
            assert len(q.explanation.strip()) > 0, f"MCQ {i+1} has empty explanation"

        # Verify all open-ended have sample answers and grading criteria
        for i, q in enumerate(worksheet.open_ended_questions):
            assert q.sample_answer, f"Open-ended question {i+1} missing sample answer"
            assert q.grading_criteria, f"Open-ended question {i+1} missing grading criteria"
            assert len(q.sample_answer.strip()) > 0, f"Open-ended question {i+1} has empty sample answer"
            assert len(q.grading_criteria.strip()) > 0, f"Open-ended question {i+1} has empty grading criteria"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
