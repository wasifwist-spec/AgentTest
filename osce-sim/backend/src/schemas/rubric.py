"""
Rubric generator module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class RubricLevel(BaseModel):
    """Performance level in rubric."""
    level_name: str = Field(..., description="Level name (e.g., 'Excellent', 'Proficient', 'Developing', 'Beginning')")
    points: int = Field(..., ge=0, description="Points awarded for this level")
    description: str = Field(..., description="Detailed description of performance at this level")


class RubricCriterion(BaseModel):
    """Individual rubric criterion."""
    criterion_name: str = Field(..., description="Name of the criterion")
    weight: Optional[int] = Field(None, ge=1, le=100, description="Weight/percentage of total grade (optional)")
    levels: List[RubricLevel] = Field(..., min_length=3, max_length=6, description="Performance levels (3-6 levels)")


class RubricOutput(BaseModel):
    """Complete rubric output structure."""

    title: str = Field(..., description="Rubric title")
    assignment_description: str = Field(..., description="Description of what is being assessed")

    criteria: List[RubricCriterion] = Field(
        ...,
        min_length=3,
        max_length=10,
        description="Grading criteria (3-10 criteria)"
    )

    total_points: int = Field(..., ge=0, description="Total possible points")

    grading_scale: Optional[str] = Field(
        None,
        description="Grading scale explanation (e.g., 'A: 90-100, B: 80-89...')"
    )

    instructions: str = Field(
        ...,
        description="Instructions for using the rubric"
    )


class RubricRequest(BaseModel):
    """Request to generate a rubric."""

    assignment_description: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Description of the assignment to create a rubric for"
    )

    num_criteria: Optional[int] = Field(
        5,
        ge=3,
        le=10,
        description="Number of criteria (3-10)"
    )

    num_levels: Optional[int] = Field(
        4,
        ge=3,
        le=6,
        description="Number of performance levels (3-6)"
    )

    total_points: Optional[int] = Field(
        100,
        ge=10,
        le=1000,
        description="Total possible points"
    )

    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title"
    )


class RubricResponse(BaseModel):
    """Response containing generated rubric."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: RubricOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
