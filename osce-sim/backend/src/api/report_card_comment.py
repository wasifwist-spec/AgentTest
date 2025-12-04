"""
Report card comment generation API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.report_card_comment import ReportCardCommentRequest, ReportCardCommentResponse
from src.services.modules.report_card_comment import report_card_comment_generator
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/report-card-comment", tags=["Report Card Comment Generator"])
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


@router.post("/generate", response_model=ReportCardCommentResponse, status_code=status.HTTP_201_CREATED)
async def generate_report_card_comment(
    request: ReportCardCommentRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate report card comments based on student strengths and growth areas.

    **Input:**
    - Student strengths (what they do well)
    - Growth areas (where they need to improve)
    - Optional: Student name, subject area, tone, length
    - Optional: Additional context

    **Output:**
    - Professional report card comment
    - Lists of strengths and growth areas mentioned
    - Comment tone information
    - Alternative versions with different approaches

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        logger.info(f"Generating report card comment for educator {educator.id}")

        comment, ai_provider, ai_model, generation_time_ms = await report_card_comment_generator.generate(
            strengths=request.strengths,
            growth_areas=request.growth_areas,
            student_name=request.student_name,
            subject_area=request.subject_area,
            tone=request.tone,
            comment_length=request.comment_length,
            additional_context=request.additional_context,
            custom_title=request.title
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=comment.title,
            content_type=ContentType.REPORT_CARD_COMMENT,
            status=ContentStatus.COMPLETED,
            input_data={
                "student_name": request.student_name,
                "subject_area": request.subject_area,
                "strengths": request.strengths,
                "growth_areas": request.growth_areas,
                "tone": request.tone,
                "comment_length": request.comment_length,
                "additional_context": request.additional_context,
                "custom_title": request.title
            },
            output_data=comment.model_dump(),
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

        logger.info(f"Report card comment created successfully: {content.id}")

        return ReportCardCommentResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=comment,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Report card comment validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Report card comment generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report card comment: {str(e)}"
        )
