"""
Text rewriter API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.text_rewriter import TextRewriterRequest, TextRewriterResponse
from src.services.modules.text_rewriter import text_rewriter
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/text-rewriter", tags=["Text Rewriter"])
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


@router.post("/generate", response_model=TextRewriterResponse, status_code=status.HTTP_201_CREATED)
async def rewrite_text(
    request: TextRewriterRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Rewrite text based on custom criteria.

    **Input:**
    - Original text
    - Custom rewrite criteria (e.g., 'More concise', 'Professional tone', 'Simpler language')
    - Optional target audience
    - Whether to preserve core meaning

    **Output:**
    - Complete rewritten text
    - Summary of changes made
    - Key improvements
    - Side-by-side comparisons of sections

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        logger.info(f"Rewriting text for educator {educator.id}")

        rewritten, ai_provider, ai_model, generation_time_ms = await text_rewriter.generate(
            original_text=request.original_text,
            rewrite_criteria=request.rewrite_criteria,
            target_audience=request.target_audience,
            preserve_meaning=request.preserve_meaning,
            custom_title=request.title
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=rewritten.title,
            content_type=ContentType.TEXT_REWRITER,
            status=ContentStatus.COMPLETED,
            input_data={
                "original_text": request.original_text,
                "rewrite_criteria": request.rewrite_criteria,
                "target_audience": request.target_audience,
                "preserve_meaning": request.preserve_meaning,
                "custom_title": request.title
            },
            output_data=rewritten.model_dump(),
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

        logger.info(f"Text rewritten successfully: {content.id}")

        return TextRewriterResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=rewritten,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Text rewriter validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Text rewriting failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to rewrite text: {str(e)}"
        )
