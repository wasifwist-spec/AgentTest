"""
Presentation generator module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class PresentationSlide(BaseModel):
    """Individual presentation slide."""
    slide_number: int = Field(..., ge=1, description="Slide number")
    title: str = Field(..., description="Slide title")
    content: List[str] = Field(..., min_length=1, description="Bullet points or content for the slide")
    speaker_notes: Optional[str] = Field(None, description="Speaker notes for this slide")


class PresentationOutput(BaseModel):
    """Complete presentation output structure."""

    title: str = Field(..., description="Presentation title")
    subtitle: Optional[str] = Field(None, description="Presentation subtitle")

    learning_objectives: List[str] = Field(
        ...,
        min_length=2,
        max_length=5,
        description="Key learning objectives"
    )

    slides: List[PresentationSlide] = Field(
        ...,
        min_length=5,
        max_length=50,
        description="Presentation slides (5-50 slides)"
    )

    key_takeaways: List[str] = Field(
        ...,
        min_length=3,
        max_length=5,
        description="Key takeaways from the presentation"
    )

    references: List[str] = Field(
        default_factory=list,
        description="References and sources"
    )


class PresentationRequest(BaseModel):
    """Request to generate a presentation."""

    topic: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Topic for the presentation"
    )

    input_information: Optional[str] = Field(
        None,
        max_length=30000,
        description="Additional information to include in the presentation"
    )

    youtube_urls: Optional[List[str]] = Field(
        None,
        max_length=5,
        description="YouTube video URLs to extract content from (max 5)"
    )

    num_slides: Optional[int] = Field(
        15,
        ge=5,
        le=50,
        description="Target number of slides (5-50)"
    )

    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title"
    )


class PresentationResponse(BaseModel):
    """Response containing generated presentation."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: PresentationOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
