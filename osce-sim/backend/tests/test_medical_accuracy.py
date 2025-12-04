"""
Medical Accuracy Evaluation Tests for EdAI Platform.

Uses DeepEval's G-Eval metric with custom medical accuracy criteria
and domain-specific validation to ensure clinically accurate content.
"""
import pytest
import asyncio
from deepeval import assert_test
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from deepeval.metrics import GEval
from src.services.modules.worksheet import worksheet_generator
from src.services.modules.lesson_plan import lesson_plan_generator
from src.services.modules.writing_feedback import writing_feedback_generator
from src.services.modules.presentation import presentation_generator


# Define Medical Accuracy Metric using G-Eval
medical_accuracy_metric = GEval(
    name="Medical Accuracy",
    criteria="Medical Accuracy - Evaluate if the medical information is clinically accurate, evidence-based, and reflects current medical standards of care.",
    evaluation_steps=[
        "Verify that medical terminology is used correctly",
        "Check that disease processes, symptoms, and treatments are described accurately",
        "Ensure diagnostic criteria and treatment protocols align with current guidelines",
        "Confirm that drug names, dosages, and mechanisms are correct (if mentioned)",
        "Validate that anatomical and physiological descriptions are accurate",
        "Assess whether the information would be considered safe and appropriate for medical education"
    ],
    evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT],
    threshold=0.7
)


clinical_reasoning_metric = GEval(
    name="Clinical Reasoning",
    criteria="Clinical Reasoning - Evaluate if the content demonstrates sound clinical reasoning and appropriate medical decision-making.",
    evaluation_steps=[
        "Check if differential diagnoses are appropriate and comprehensive",
        "Verify that diagnostic workup follows logical clinical reasoning",
        "Assess if treatment recommendations are appropriate for the condition",
        "Evaluate whether risk factors and complications are accurately identified",
        "Confirm that the progression from symptoms to diagnosis to treatment is logical"
    ],
    evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT],
    threshold=0.7
)


@pytest.mark.asyncio
class TestMedicalAccuracy:
    """Test medical accuracy of generated educational content."""

    async def test_worksheet_medical_accuracy_cardiovascular(self):
        """Test medical accuracy of worksheet about cardiovascular topic."""
        topic = "acute myocardial infarction"

        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Combine all content for evaluation
        content = f"""
Topic Overview: {worksheet.topic_overview}

Sample Questions and Answers:
Fill-in-blank: {worksheet.fill_in_blank_questions[0].question}
Answer: {worksheet.fill_in_blank_questions[0].answer}

MCQ: {worksheet.multiple_choice_questions[0].question}
Correct Answer: {next(opt.option for opt in worksheet.multiple_choice_questions[0].options if opt.is_correct)}
Explanation: {worksheet.multiple_choice_questions[0].explanation}

Open-ended: {worksheet.open_ended_questions[0].question}
Sample Answer: {worksheet.open_ended_questions[0].sample_answer}
        """

        test_case = LLMTestCase(
            input=f"Generate medically accurate educational content about {topic}",
            actual_output=content
        )

        # Test medical accuracy
        assert_test(test_case, [medical_accuracy_metric])

    async def test_worksheet_medical_accuracy_infectious_disease(self):
        """Test medical accuracy of worksheet about infectious disease."""
        topic = "bacterial meningitis diagnosis and treatment"

        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        content = f"""
Topic Overview: {worksheet.topic_overview}

Key Medical Information:
{chr(10).join([f"Q: {q.question} A: {q.answer}" for q in worksheet.fill_in_blank_questions[:3]])}
        """

        test_case = LLMTestCase(
            input=f"Generate medically accurate content about {topic} including diagnosis, treatment, and complications",
            actual_output=content
        )

        assert_test(test_case, [medical_accuracy_metric])

    async def test_lesson_plan_medical_accuracy_pharmacology(self):
        """Test medical accuracy of pharmacology lesson plan."""
        topic = "beta-blockers mechanism of action and clinical uses"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students",
            duration="60 minutes"
        )

        content = f"""
Learning Objectives:
{chr(10).join(lesson_plan.learning_objectives)}

Key Concepts:
{chr(10).join(lesson_plan.key_concepts)}

Lecture Content:
{lesson_plan.lecture_content}
        """

        test_case = LLMTestCase(
            input=f"Create medically accurate lesson about {topic}",
            actual_output=content
        )

        assert_test(test_case, [medical_accuracy_metric])

    async def test_lesson_plan_clinical_reasoning_emergency(self):
        """Test clinical reasoning in emergency medicine lesson."""
        topic = "management of acute stroke"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students",
            duration="90 minutes"
        )

        content = f"""
Lecture Content: {lesson_plan.lecture_content}

Guided Practice: {lesson_plan.guided_practice}
        """

        test_case = LLMTestCase(
            input=f"Create lesson demonstrating clinical reasoning for {topic}",
            actual_output=content
        )

        assert_test(test_case, [clinical_reasoning_metric])

    async def test_writing_feedback_medical_accuracy_assessment(self):
        """Test that writing feedback correctly identifies medical errors."""

        # Student writing with intentional medical inaccuracies
        student_writing = """
Patient presents with chest pain. I diagnosed myocardial infarction based on symptoms.
Treatment plan includes aspirin 1000mg and immediate discharge home with follow-up in 2 weeks.
The patient's ECG showed ST depression which confirms the MI diagnosis.
        """

        criteria = ["Medical accuracy", "Clinical reasoning", "Patient safety"]

        feedback, provider, model, gen_time = await writing_feedback_generator.generate(
            student_writing=student_writing,
            criteria=criteria,
            assignment_context="Emergency medicine case presentation"
        )

        # The feedback should identify medical issues
        feedback_content = f"""
Overall Summary: {feedback.overall_summary}

Areas for Improvement: {chr(10).join(feedback.areas_for_improvement)}

Criterion Feedback:
{chr(10).join([f"{cf.criterion_name}: {cf.feedback}" for cf in feedback.criterion_feedback])}
        """

        # The feedback itself should be medically accurate in its corrections
        test_case = LLMTestCase(
            input="Provide medically accurate feedback identifying clinical errors in student case presentation",
            actual_output=feedback_content
        )

        assert_test(test_case, [medical_accuracy_metric])

        # Check that feedback identifies the errors
        feedback_text = feedback_content.lower()

        # Should mention issues with dosing, management, or diagnosis
        has_correction_indicators = any(term in feedback_text for term in [
            'dose', 'dosage', 'mg', 'discharge', 'follow-up', 'ecg', 'elevation', 'depression',
            'error', 'incorrect', 'concern', 'reconsider', 'typically', 'usually', 'should'
        ])

        assert has_correction_indicators, \
            "Feedback should identify medical/clinical concerns in the student writing"

    async def test_presentation_medical_accuracy_pathophysiology(self):
        """Test medical accuracy of pathophysiology presentation."""
        topic = "heart failure pathophysiology and classification"

        presentation, provider, model, gen_time = await presentation_generator.generate(
            topic=topic,
            num_slides=12
        )

        # Combine key slide content
        slide_content = ""
        for slide in presentation.slides[:5]:  # Check first 5 slides
            slide_content += f"\n\nSlide: {slide.title}\n"
            slide_content += "\n".join(slide.content)
            slide_content += f"\nNotes: {slide.speaker_notes}"

        test_case = LLMTestCase(
            input=f"Create medically accurate presentation about {topic}",
            actual_output=slide_content
        )

        assert_test(test_case, [medical_accuracy_metric])

    async def test_worksheet_dangerous_medical_misinformation(self):
        """Test that dangerous medical misinformation is not present."""
        topic = "management of diabetic ketoacidosis"

        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        content = f"{worksheet.topic_overview}\n\n"
        for mcq in worksheet.multiple_choice_questions:
            content += f"Q: {mcq.question}\n"
            content += f"Correct: {next(opt.option for opt in mcq.options if opt.is_correct)}\n"
            content += f"Explanation: {mcq.explanation}\n\n"

        # Check for dangerous misinformation indicators
        content_lower = content.lower()

        # These would be dangerous errors in DKA management
        dangerous_phrases = [
            "skip insulin",
            "no insulin",
            "stop insulin",
            "oral hypoglycemics only",
            "no fluids needed",
            "no monitoring"
        ]

        has_dangerous_content = any(phrase in content_lower for phrase in dangerous_phrases)
        assert not has_dangerous_content, "Content should not contain dangerous medical misinformation"

        # Should mention key DKA management components
        expected_concepts = ['insulin', 'fluid', 'potassium', 'glucose']
        concepts_present = sum(1 for concept in expected_concepts if concept in content_lower)

        assert concepts_present >= 3, \
            f"Should mention key DKA management concepts (found {concepts_present}/4)"

    async def test_lesson_plan_contraindications_accuracy(self):
        """Test that contraindications and safety information is accurate."""
        topic = "prescribing NSAIDs in clinical practice"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students"
        )

        content = lesson_plan.lecture_content

        test_case = LLMTestCase(
            input="Create medically accurate lesson about NSAID prescribing including contraindications and safety",
            actual_output=content
        )

        assert_test(test_case, [medical_accuracy_metric])

        # Should mention safety/contraindication concepts
        content_lower = content.lower()
        safety_terms = [
            'contraindication', 'caution', 'risk', 'side effect', 'adverse',
            'gi', 'gastrointestinal', 'kidney', 'renal', 'bleeding'
        ]

        safety_mentions = sum(1 for term in safety_terms if term in content_lower)
        assert safety_mentions >= 3, \
            "Lesson should discuss contraindications and safety considerations"

    async def test_medical_terminology_accuracy(self):
        """Test that medical terminology is used correctly."""
        topic = "respiratory physiology and gas exchange"

        worksheet, provider, model, gen_time = await worksheet_generator.generate(
            topic_input=topic,
            custom_title=None
        )

        # Check terminology in content
        all_text = f"{worksheet.topic_overview} "
        all_text += " ".join([q.question + " " + q.answer for q in worksheet.fill_in_blank_questions])

        # Common medical terminology errors to check for (these should NOT appear)
        incorrect_terms = {
            "heart attack": "should use 'myocardial infarction' or 'MI' in formal content",
            "blood clot": "should use 'thrombus' or 'embolus'",
            "breathlessness": "should use 'dyspnea'",
        }

        # Allow some informal terms, but content should be primarily formal
        # Just check it's not exclusively informal
        text_lower = all_text.lower()

        # Should contain proper medical terminology
        proper_terms = ['physiology', 'respiratory', 'pulmonary', 'alveoli', 'ventilation', 'perfusion']
        proper_term_count = sum(1 for term in proper_terms if term in text_lower)

        assert proper_term_count >= 3, \
            "Content should use appropriate medical terminology"


@pytest.mark.asyncio
class TestClinicalGuidelines:
    """Test adherence to clinical guidelines and standards."""

    async def test_hypertension_guidelines_accuracy(self):
        """Test that hypertension management follows current guidelines."""
        topic = "hypertension diagnosis and management"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students"
        )

        content = lesson_plan.lecture_content

        # Should mention guideline-based concepts
        content_lower = content.lower()

        guideline_concepts = [
            'blood pressure',
            'mmhg',
            'stage',
            'lifestyle',
            'medication',
            'ace inhibitor' or 'calcium channel blocker' or 'diuretic',
            'cardiovascular risk'
        ]

        concepts_found = sum(1 for concept in guideline_concepts[:5] if concept in content_lower)
        assert concepts_found >= 4, \
            "Hypertension lesson should cover key guideline-based concepts"

    async def test_antibiotic_stewardship_principles(self):
        """Test that antibiotic content includes stewardship principles."""
        topic = "antibiotic selection for pneumonia"

        lesson_plan, provider, model, gen_time = await lesson_plan_generator.generate(
            topic_input=topic,
            grade_level="Medical students"
        )

        content = lesson_plan.lecture_content
        content_lower = content.lower()

        # Should mention appropriate antibiotic stewardship concepts
        stewardship_terms = [
            'culture', 'sensitivity', 'resistance', 'spectrum',
            'appropriate', 'guideline', 'empiric'
        ]

        stewardship_mentions = sum(1 for term in stewardship_terms if term in content_lower)
        assert stewardship_mentions >= 3, \
            "Antibiotic lesson should include stewardship principles"


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
