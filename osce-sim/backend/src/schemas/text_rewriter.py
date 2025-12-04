"""
Text rewriter module schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class RewrittenSection(BaseModel):
    """Original and rewritten section comparison."""
    section_name: str = Field(..., description="Section name or identifier")
    original_excerpt: str = Field(..., description="Excerpt from original text")
    rewritten_text: str = Field(..., description="Rewritten version")
    changes_made: List[str] = Field(..., description="List of specific changes made")


class TextRewriterOutput(BaseModel):
    """Complete text rewriter output structure."""

    title: str = Field(..., description="Title for the rewriting task")

    rewritten_text: str = Field(
        ...,
        min_length=10,
        description="Complete rewritten text"
    )

    summary_of_changes: str = Field(
        ...,
        min_length=50,
        description="Overall summary of changes made"
    )

    key_improvements: List[str] = Field(
        ...,
        min_length=2,
        max_length=8,
        description="Key improvements made"
    )

    section_comparisons: Optional[List[RewrittenSection]] = Field(
        None,
        description="Side-by-side comparisons of original and rewritten sections"
    )


class TextRewriterRequest(BaseModel):
    """Request to rewrite text."""

    original_text: str = Field(
        ...,
        min_length=10,
        max_length=50000,
        description="Original text to rewrite"
    )

    rewrite_criteria: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Custom criteria for rewriting (e.g., ['More concise', 'Professional tone', 'Simpler language', 'Add medical terminology'])"
    )

    target_audience: Optional[str] = Field(
        None,
        max_length=500,
        description="Target audience for the rewritten text (e.g., 'Medical students', 'Patients', 'Healthcare professionals')"
    )

    preserve_meaning: bool = Field(
        True,
        description="Whether to preserve the core meaning/message"
    )

    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title"
    )


class TextRewriterResponse(BaseModel):
    """Response containing rewritten text."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: TextRewriterOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
