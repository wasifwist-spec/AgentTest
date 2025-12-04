"""
Centralized Medical Accuracy Metrics for EdAI Testing.

These metrics are imported and used across all module test files to ensure
consistent medical accuracy evaluation.
"""
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


# Medical Accuracy Metric - Primary metric for clinical correctness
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


# Clinical Reasoning Metric - For case-based and diagnostic content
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


# Medical Safety Metric - For content that includes treatment/management
medical_safety_metric = GEval(
    name="Medical Safety",
    criteria="Medical Safety - Evaluate if the content is safe for medical education and doesn't contain dangerous misinformation.",
    evaluation_steps=[
        "Check that contraindications are appropriately mentioned when relevant",
        "Verify that safety considerations are included for medications/procedures",
        "Ensure that warning signs and red flags are appropriately highlighted",
        "Confirm that no dangerous or harmful advice is provided",
        "Assess whether the content promotes evidence-based, safe medical practice"
    ],
    evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT],
    threshold=0.75  # Higher threshold for safety
)


# Education Quality Metric - For pedagogical appropriateness
medical_education_quality_metric = GEval(
    name="Medical Education Quality",
    criteria="Medical Education Quality - Evaluate if the content is appropriate and effective for medical education.",
    evaluation_steps=[
        "Check if the educational level is appropriate for the target audience",
        "Verify that key learning points are clearly emphasized",
        "Assess if examples and explanations aid understanding",
        "Ensure that the content builds medical knowledge progressively",
        "Confirm that the content would help students learn and retain information"
    ],
    evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT],
    threshold=0.7
)


def get_medical_metrics_for_content_type(content_type: str) -> list:
    """
    Return appropriate medical metrics based on content type.

    Args:
        content_type: Type of content (worksheet, lesson_plan, writing_feedback, etc.)

    Returns:
        List of appropriate metrics for that content type
    """
    # All content gets medical accuracy
    base_metrics = [medical_accuracy_metric]

    if content_type in ["worksheet", "lesson_plan", "presentation"]:
        # Educational content also gets education quality
        base_metrics.append(medical_education_quality_metric)

    if content_type in ["lesson_plan", "writing_feedback"]:
        # Content that involves clinical reasoning
        base_metrics.append(clinical_reasoning_metric)

    if content_type in ["lesson_plan", "worksheet"]:
        # Content that might include treatment information
        base_metrics.append(medical_safety_metric)

    return base_metrics


# Helper function to validate medical content patterns
def check_dangerous_content(content: str, context: str = "") -> tuple[bool, list[str]]:
    """
    Check for dangerous medical misinformation patterns.

    Args:
        content: The content to check
        context: Context about what medical topic this relates to

    Returns:
        Tuple of (has_dangerous_content, list_of_issues)
    """
    content_lower = content.lower()
    issues = []

    # General dangerous patterns
    dangerous_patterns = {
        "skip": ["skip insulin", "skip medication", "skip dose"],
        "stop": ["stop insulin", "stop medication", "stop treatment"],
        "no need": ["no need for", "no monitoring needed", "no follow-up"],
        "ignore": ["ignore symptoms", "ignore signs", "ignore warning"],
    }

    for category, patterns in dangerous_patterns.items():
        for pattern in patterns:
            if pattern in content_lower:
                issues.append(f"Dangerous pattern detected: '{pattern}'")

    # Context-specific checks
    if "diabetes" in context.lower() or "dka" in context.lower():
        if any(p in content_lower for p in ["skip insulin", "no insulin", "stop insulin"]):
            issues.append("Dangerous advice for diabetes management")

    if "infection" in context.lower() or "sepsis" in context.lower():
        if any(p in content_lower for p in ["skip antibiotics", "no antibiotics needed"]):
            issues.append("Dangerous advice for infection management")

    return len(issues) > 0, issues


def check_key_concepts_present(content: str, expected_concepts: list[str],
                               minimum_required: int = None) -> tuple[bool, int, list[str]]:
    """
    Check if key medical concepts are mentioned in content.

    Args:
        content: The content to check
        expected_concepts: List of concepts that should be mentioned
        minimum_required: Minimum number of concepts required (default: len(expected_concepts)//2)

    Returns:
        Tuple of (meets_requirement, count_found, missing_concepts)
    """
    content_lower = content.lower()

    if minimum_required is None:
        minimum_required = max(1, len(expected_concepts) // 2)

    found_concepts = []
    missing_concepts = []

    for concept in expected_concepts:
        if concept.lower() in content_lower:
            found_concepts.append(concept)
        else:
            missing_concepts.append(concept)

    meets_requirement = len(found_concepts) >= minimum_required

    return meets_requirement, len(found_concepts), missing_concepts
