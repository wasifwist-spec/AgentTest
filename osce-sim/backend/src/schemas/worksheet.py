"""
Worksheet module schemas.
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime


class MultipleChoiceOption(BaseModel):
    """Multiple choice option."""
    option: str = Field(..., description="The option text")
    is_correct: bool = Field(..., description="Whether this is the correct answer")


class FillInBlankQuestion(BaseModel):
    """Fill-in-the-blank question."""
    question: str = Field(..., description="The question with blank indicated by ___")
    answer: str = Field(..., description="The correct answer for the blank")


class MultipleChoiceQuestion(BaseModel):
    """Multiple choice question."""
    question: str = Field(..., description="The question text")
    options: List[MultipleChoiceOption] = Field(..., min_length=4, max_length=4, description="Exactly 4 options")
    explanation: str = Field(..., description="Explanation of the correct answer")

    @field_validator("options")
    @classmethod
    def validate_options(cls, v: List[MultipleChoiceOption]) -> List[MultipleChoiceOption]:
        """Ensure exactly 4 options with exactly 1 correct."""
        if len(v) != 4:
            raise ValueError("Must have exactly 4 options")
        correct_count = sum(1 for opt in v if opt.is_correct)
        if correct_count != 1:
            raise ValueError("Must have exactly 1 correct answer")
        return v


class OpenEndedQuestion(BaseModel):
    """Open-ended question."""
    question: str = Field(..., description="The question text")
    sample_answer: str = Field(..., description="A sample/model answer")
    grading_criteria: str = Field(..., description="What to look for in student answers")


class WorksheetOutput(BaseModel):
    """Complete worksheet output structure."""

    title: str = Field(..., description="Worksheet title")
    topic_overview: str = Field(..., min_length=100, description="2-3 paragraph overview of the topic")

    fill_in_blank_questions: List[FillInBlankQuestion] = Field(
        ...,
        min_length=5,
        max_length=5,
        description="Exactly 5 fill-in-the-blank questions"
    )
    word_bank: List[str] = Field(..., min_length=5, description="Word bank for fill-in-the-blank (includes all answers)")

    multiple_choice_questions: List[MultipleChoiceQuestion] = Field(
        ...,
        min_length=5,
        max_length=5,
        description="Exactly 5 multiple choice questions"
    )

    open_ended_questions: List[OpenEndedQuestion] = Field(
        ...,
        min_length=3,
        max_length=3,
        description="Exactly 3 open-ended questions"
    )

    @field_validator("fill_in_blank_questions")
    @classmethod
    def validate_fill_in_blank(cls, v: List[FillInBlankQuestion]) -> List[FillInBlankQuestion]:
        """Ensure exactly 5 fill-in-the-blank questions."""
        if len(v) != 5:
            raise ValueError("Must have exactly 5 fill-in-the-blank questions")
        return v

    @field_validator("multiple_choice_questions")
    @classmethod
    def validate_multiple_choice(cls, v: List[MultipleChoiceQuestion]) -> List[MultipleChoiceQuestion]:
        """Ensure exactly 5 multiple choice questions."""
        if len(v) != 5:
            raise ValueError("Must have exactly 5 multiple choice questions")
        return v

    @field_validator("open_ended_questions")
    @classmethod
    def validate_open_ended(cls, v: List[OpenEndedQuestion]) -> List[OpenEndedQuestion]:
        """Ensure exactly 3 open-ended questions."""
        if len(v) != 3:
            raise ValueError("Must have exactly 3 open-ended questions")
        return v


class WorksheetGenerateRequest(BaseModel):
    """Request to generate a worksheet."""

    topic_input: str = Field(
        ...,
        min_length=1,
        max_length=20000,
        description="Topic name (e.g., 'cystic fibrosis') or detailed topic information"
    )
    title: Optional[str] = Field(
        None,
        max_length=200,
        description="Optional custom title (auto-generated if not provided)"
    )


class WorksheetResponse(BaseModel):
    """Response containing generated worksheet."""

    id: str
    title: str
    content_type: str
    status: str
    output_data: WorksheetOutput
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_time_ms: Optional[int]
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
