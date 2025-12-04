"""
Writing feedback generation API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.writing_feedback import WritingFeedbackRequest, WritingFeedbackResponse
from src.services.modules.writing_feedback import writing_feedback_generator
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/writing-feedback", tags=["Writing Feedback"])
logger = logging.getLogger(__name__)


async def get_current_educator_optional(
    db: AsyncSession = Depends(get_db)
) -> Optional[Educator]:
    """Get current educator, or create a test educator if auth is disabled."""
    if settings.DISABLE_AUTH:
        from sqlalchemy import select
        result = await db.execute(select(Educator).where(Educator.email == "test@example.com"))
        educator = result.scalar_one_or_none()

        if not educator:
            from src.services.auth import AuthService
            educator = Educator(
                email="test@example.com",
                password_hash=AuthService.hash_password("test123"),
                full_name="Test Educator",
                institution="Test Institution",
            )
            db.add(educator)
            await db.commit()
            await db.refresh(educator)
            logger.info("Created test educator (AUTH DISABLED)")

        return educator
    else:
        from fastapi.security import HTTPBearer
        security = HTTPBearer()
        credentials = await security(None)
        return await get_current_educator(credentials=credentials, db=db)


@router.post("/generate", response_model=WritingFeedbackResponse, status_code=status.HTTP_201_CREATED)
async def generate_writing_feedback(
    request: WritingFeedbackRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate feedback on student writing based on custom criteria.

    **Input:**
    - Student writing text
    - Custom evaluation criteria (e.g., Clinical Reasoning, Medical Terminology, Patient Communication)
    - Optional assignment context

    **Output:**
    - Overall summary and score
    - Strengths and areas for improvement
    - Detailed feedback for each criterion with scores
    - Specific recommendations

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        logger.info(f"Generating writing feedback for educator {educator.id}")

        feedback, ai_provider, ai_model, generation_time_ms = await writing_feedback_generator.generate(
            student_writing=request.student_writing,
            criteria=request.criteria,
            custom_title=request.title,
            assignment_context=request.assignment_context
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=feedback.title,
            content_type=ContentType.WRITING_FEEDBACK,
            status=ContentStatus.COMPLETED,
            input_data={
                "student_writing": request.student_writing,
                "criteria": request.criteria,
                "custom_title": request.title,
                "assignment_context": request.assignment_context
            },
            output_data=feedback.model_dump(),
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
        )

        db.add(content)
        await db.commit()
        await db.refresh(content)

        # Update educator storage
        import json
        estimated_size = len(json.dumps(content.output_data))
        educator.storage_used += estimated_size
        content.file_size_bytes = estimated_size
        await db.commit()

        logger.info(f"Writing feedback created successfully: {content.id}")

        return WritingFeedbackResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=feedback,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Writing feedback validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Writing feedback generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate writing feedback: {str(e)}"
        )
