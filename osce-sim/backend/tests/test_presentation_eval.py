"""
DeepEval evaluation tests for Presentation Generator module.

Tests the quality, organization, and effectiveness of generated presentations.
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
from src.services.modules.presentation import presentation_generator


@pytest.mark.asyncio
class TestPresentationQuality:
    """Test presentation generation quality using DeepEval metrics."""

    async def test_presentation_topic_relevancy(self):
        """Test that presentation content is relevant to the topic."""
        topic = "acute kidney injury"
        num_slides = 12

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=num_slides
        )

        # Combine slide content for relevancy check
        slides_content = "\n".join([
            f"Slide {slide.slide_number}: {slide.title}\n" + "\n".join(slide.content)
            for slide in presentation.slides
        ])

        test_case = LLMTestCase(
            input=f"Create a presentation about {topic}",
            actual_output=slides_content,
            retrieval_context=[topic]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])

    async def test_presentation_structure_completeness(self):
        """Test that presentation has all required components."""
        topic = "diabetes management"
        num_slides = 10

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=num_slides
        )

        # Verify structure
        assert len(presentation.title.strip()) > 0, "Should have a title"
        assert 2 <= len(presentation.learning_objectives) <= 5, "Should have 2-5 learning objectives"

        # Should have approximately the requested number of slides (±2)
        assert num_slides - 2 <= len(presentation.slides) <= num_slides + 2, \
            f"Should have approximately {num_slides} slides, got {len(presentation.slides)}"

        assert len(presentation.key_takeaways) >= 2, "Should have at least 2 key takeaways"
        assert len(presentation.references) >= 1, "Should have at least 1 reference"

        # Verify each slide has required components
        for i, slide in enumerate(presentation.slides):
            assert slide.slide_number == i + 1, f"Slide {i+1} should have correct number"
            assert len(slide.title.strip()) > 0, f"Slide {i+1} should have a title"
            assert 2 <= len(slide.content) <= 6, f"Slide {i+1} should have 2-6 bullet points"
            assert len(slide.speaker_notes.strip()) > 0, f"Slide {i+1} should have speaker notes"

    async def test_presentation_with_input_information_faithfulness(self):
        """Test that presentation stays faithful to provided input information."""
        topic = "heart failure"
        input_info = """
Heart failure is a chronic condition where the heart cannot pump blood effectively.
Main types: systolic (HFrEF) and diastolic (HFpEF).
Common causes: coronary artery disease, hypertension, valvular disease.
Symptoms: dyspnea, fatigue, edema, orthopnea.
Treatment includes ACE inhibitors, beta blockers, diuretics, and lifestyle modifications.
"""

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=8,
            input_information=input_info
        )

        # Combine lecture content
        slides_content = " ".join([
            " ".join(slide.content) for slide in presentation.slides
        ])

        test_case = LLMTestCase(
            input=f"Create a presentation about {topic} using the provided information",
            actual_output=slides_content,
            retrieval_context=[input_info]
        )

        faithfulness_metric = FaithfulnessMetric(threshold=0.7)
        assert_test(test_case, [faithfulness_metric])

    async def test_presentation_no_hallucination(self):
        """Test that presentation doesn't contain hallucinated information."""
        topic = "stroke management"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=10
        )

        # Combine all slide content and speaker notes
        all_content = ""
        for slide in presentation.slides:
            all_content += f"{slide.title} "
            all_content += " ".join(slide.content) + " "
            all_content += slide.speaker_notes + " "

        test_case = LLMTestCase(
            input=f"Create medically accurate presentation content about {topic}",
            actual_output=all_content,
            context=[f"Medical presentation about {topic}"]
        )

        hallucination_metric = HallucinationMetric(threshold=0.7)
        assert_test(test_case, [hallucination_metric])

    async def test_presentation_learning_objectives_alignment(self):
        """Test that slides align with stated learning objectives."""
        topic = "ventilator management"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=12
        )

        objectives_text = " ".join(presentation.learning_objectives)
        slides_content = " ".join([
            " ".join(slide.content) for slide in presentation.slides
        ])

        test_case = LLMTestCase(
            input=f"Create slides that help achieve these learning objectives: {objectives_text}",
            actual_output=slides_content,
            retrieval_context=[objectives_text]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.6)
        assert_test(test_case, [relevancy_metric])

    async def test_presentation_speaker_notes_contextual_relevancy(self):
        """Test that speaker notes provide relevant additional context."""
        topic = "anaphylaxis"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=8
        )

        # Check that speaker notes are contextually relevant to slide content
        for slide in presentation.slides:
            slide_content = " ".join(slide.content)

            test_case = LLMTestCase(
                input=f"Provide speaker notes for slide about: {slide.title}",
                actual_output=slide.speaker_notes,
                retrieval_context=[slide_content, slide.title]
            )

            contextual_metric = ContextualRelevancyMetric(threshold=0.6)
            assert_test(test_case, [contextual_metric])

            # Only test first 3 slides to keep test time reasonable
            if slide.slide_number >= 3:
                break

    async def test_presentation_custom_title(self):
        """Test that custom title is respected."""
        topic = "sepsis"
        custom_title = "Emergency Management of Sepsis"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=10,
            custom_title=custom_title
        )

        assert presentation.title == custom_title, "Custom title should be used"

    async def test_presentation_generation_time(self):
        """Test that presentation generation completes in reasonable time."""
        topic = "pneumonia"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=10
        )

        # Should complete in under 45 seconds (45000ms)
        assert gen_time < 45000, f"Generation took {gen_time}ms, should be under 45000ms"
        assert gen_time > 0, "Generation time should be positive"

    async def test_presentation_slide_content_conciseness(self):
        """Test that slide content is concise and appropriate for slides."""
        topic = "hypertension"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=10
        )

        # Slide content should be concise (not too long for a slide)
        for slide in presentation.slides:
            for bullet in slide.content:
                # Each bullet point should be under 200 characters for readability
                assert len(bullet) < 200, \
                    f"Slide {slide.slide_number} bullet too long ({len(bullet)} chars): {bullet[:50]}..."

    async def test_presentation_with_youtube_urls(self):
        """Test presentation generation with YouTube URL references."""
        topic = "ECG interpretation"
        youtube_urls = [
            "https://www.youtube.com/watch?v=example1",
            "https://www.youtube.com/watch?v=example2"
        ]

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=10,
            youtube_urls=youtube_urls
        )

        # Should still generate valid presentation even with YouTube URLs
        assert len(presentation.slides) > 0, "Should generate slides with YouTube URLs"
        assert len(presentation.title.strip()) > 0, "Should have title"

    async def test_presentation_key_takeaways_quality(self):
        """Test that key takeaways summarize important points."""
        topic = "thyroid disorders"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=12
        )

        # Key takeaways should be substantive
        assert len(presentation.key_takeaways) >= 2, "Should have at least 2 key takeaways"

        for takeaway in presentation.key_takeaways:
            assert len(takeaway.strip()) > 15, "Each takeaway should be substantial"

        # Takeaways should be relevant to the topic
        takeaways_text = " ".join(presentation.key_takeaways)

        test_case = LLMTestCase(
            input=f"Provide key takeaways for a presentation on {topic}",
            actual_output=takeaways_text,
            retrieval_context=[topic]
        )

        relevancy_metric = AnswerRelevancyMetric(threshold=0.7)
        assert_test(test_case, [relevancy_metric])


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
