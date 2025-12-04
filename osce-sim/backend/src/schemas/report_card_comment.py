"""
Report card comment generator module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ReportCardCommentOutput(BaseModel):
    """Complete report card comment output structure."""

    title: str = Field(..., description="Comment title (e.g., student name + subject)")

    overall_comment: str = Field(
        ...,
        min_length=50,
        max_length=1000,
        description="Complete report card comment"
    )

    strengths_highlighted: List[str] = Field(
        ...,
        min_length=1,
        max_length=5,
        description="Specific strengths mentioned in the comment"
    )

    growth_areas_mentioned: List[str] = Field(
        ...,
        min_length=1,
        max_length=5,
        description="Growth areas addressed in the comment"
    )

    tone: str = Field(
        ...,
        description="Tone of the comment (e.g., 'Encouraging and supportive', 'Professional and constructive')"
    )

    alternative_versions: Optional[List[str]] = Field(
        None,
        description="Alternative versions of the comment with different tones/approaches"
    )


class ReportCardCommentRequest(BaseModel):
    """Request to generate report card comments."""

    student_name: Optional[str] = Field(
        None,
        max_length=200,
        description="Student name (optional, will use 'the student' if not provided)"
    )

    subject_area: Optional[str] = Field(
        None,
        max_length=200,
        description="Subject area (e.g., 'Clinical Skills', 'Anatomy', 'Patient Care')"
    )

    strengths: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Student strengths to highlight"
    )

    growth_areas: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Areas where student needs to grow"
    )

    tone: Optional[str] = Field(
        "encouraging",
        description="Desired tone (e.g., 'encouraging', 'constructive', 'formal', 'supportive')"
    )

    comment_length: Optional[str] = Field(
        "medium",
        description="Desired length: 'brief' (2-3 sentences), 'medium' (4-6 sentences), 'detailed' (7-10 sentences)"
    )

    additional_context: Optional[str] = Field(
        None,
        max_length=2000,
        description="Additional context or specific achievements/incidents to mention"
    )

    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title"
    )


class ReportCardCommentResponse(BaseModel):
    """Response containing generated report card comment."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: ReportCardCommentOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
