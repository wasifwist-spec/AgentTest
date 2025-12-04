"""
Lesson plan module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class LessonPlanOutput(BaseModel):
    """Complete lesson plan output structure."""

    title: str = Field(..., description="Lesson title")
    grade_level: str = Field(..., description="Suggested grade level or age range")
    duration: str = Field(..., description="Estimated lesson duration (e.g., '45 minutes', '1 hour')")

    learning_objectives: List[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="2-5 clear, measurable learning objectives"
    )

    key_concepts: List[str] = Field(
        ...,
        min_length=3,
        max_length=8,
        description="3-8 key points/concepts to be conveyed"
    )

    materials_needed: List[str] = Field(
        ...,
        min_length=1,
        description="List of materials and resources needed"
    )

    opening: str = Field(
        ...,
        min_length=100,
        description="Opening/hook to engage students (2-3 paragraphs)"
    )

    lecture_content: str = Field(
        ...,
        min_length=200,
        description="Main lecture content with detailed explanation"
    )

    video_suggestions: List[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="2-5 suggested video topics or search queries (not URLs)"
    )

    student_engagement_activities: List[str] = Field(
        ...,
        min_length=2,
        max_length=4,
        description="2-4 activities to keep students engaged during lecture"
    )

    guided_practice: str = Field(
        ...,
        min_length=150,
        description="Detailed guided practice activity (group or individual)"
    )

    independent_practice: str = Field(
        ...,
        min_length=100,
        description="Independent practice activity for students"
    )

    closing: str = Field(
        ...,
        min_length=100,
        description="Lesson closing and summary (2-3 paragraphs)"
    )

    homework: str = Field(
        ...,
        min_length=50,
        description="Homework assignment details"
    )

    assessment_strategies: List[str] = Field(
        ...,
        min_length=2,
        max_length=4,
        description="2-4 strategies to assess student understanding"
    )

    differentiation_tips: List[str] = Field(
        ...,
        min_length=2,
        max_length=4,
        description="2-4 tips for differentiating instruction"
    )


class LessonPlanGenerateRequest(BaseModel):
    """Request to generate a lesson plan."""

    topic_input: str = Field(
        ...,
        min_length=1,
        max_length=20000,
        description="Topic name or detailed topic information"
    )
    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title (auto-generated if not provided)"
    )
    grade_level: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional grade level (e.g., '9th grade', 'High School')"
    )
    duration: Optional[str] = Field(
        None,
        max_length=50,
        description="Optional lesson duration (e.g., '45 minutes', '1 hour')"
    )


class LessonPlanResponse(BaseModel):
    """Response containing generated lesson plan."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: LessonPlanOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
