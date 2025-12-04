"""
Writing feedback module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class FeedbackCriterion(BaseModel):
    """Individual feedback criterion."""
    criterion_name: str = Field(..., description="Name of the criterion (e.g., 'Clinical Reasoning', 'Medical Terminology')")
    score: Optional[int] = Field(None, ge=1, le=10, description="Score out of 10 (optional)")
    feedback: str = Field(..., description="Detailed feedback for this criterion")
    suggestions: List[str] = Field(..., description="Specific suggestions for improvement")


class WritingFeedbackOutput(BaseModel):
    """Complete writing feedback output structure."""

    title: str = Field(..., description="Feedback title")
    overall_summary: str = Field(..., min_length=100, description="Overall summary of the writing quality")

    strengths: List[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="Key strengths identified in the writing"
    )

    areas_for_improvement: List[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="Key areas needing improvement"
    )

    criterion_feedback: List[FeedbackCriterion] = Field(
        ...,
        min_length=1,
        description="Detailed feedback for each criterion"
    )

    overall_score: Optional[int] = Field(
        None,
        ge=1,
        le=100,
        description="Overall score out of 100 (optional)"
    )

    recommendations: str = Field(
        ...,
        min_length=100,
        description="Specific recommendations for next steps"
    )


class WritingFeedbackRequest(BaseModel):
    """Request to generate writing feedback."""

    student_writing: str = Field(
        ...,
        min_length=10,
        max_length=50000,
        description="The student's writing to provide feedback on"
    )

    criteria: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Custom criteria to evaluate (e.g., ['Clinical Reasoning', 'Medical Terminology', 'Patient Communication'])"
    )

    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title for the feedback"
    )

    assignment_context: Optional[str] = Field(
        None,
        max_length=5000,
        description="Optional context about the assignment (e.g., 'Case presentation on diabetes management')"
    )


class WritingFeedbackResponse(BaseModel):
    """Response containing generated writing feedback."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: WritingFeedbackOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
