"""
Presentation generation API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.presentation import PresentationRequest, PresentationResponse
from src.services.modules.presentation import presentation_generator
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/presentation", tags=["Presentation Generator"])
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


@router.post("/generate", response_model=PresentationResponse, status_code=status.HTTP_201_CREATED)
async def generate_presentation(
    request: PresentationRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a presentation with slides based on topic, input information, and/or YouTube videos.

    **Input:**
    - Topic for the presentation
    - Optional: Additional input information
    - Optional: YouTube video URLs to extract content from
    - Target number of slides (5-50)

    **Output:**
    - Title and subtitle
    - Learning objectives
    - Complete slide deck with titles, content, and speaker notes
    - Key takeaways
    - References

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        logger.info(f"Generating presentation for educator {educator.id}")

        presentation, ai_provider, ai_model, generation_time_ms = await presentation_generator.generate(
            topic=request.topic,
            num_slides=request.num_slides,
            input_information=request.input_information,
            youtube_urls=request.youtube_urls,
            custom_title=request.title
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=presentation.title,
            content_type=ContentType.PRESENTATION,
            status=ContentStatus.COMPLETED,
            input_data={
                "topic": request.topic,
                "input_information": request.input_information,
                "youtube_urls": request.youtube_urls,
                "num_slides": request.num_slides,
                "custom_title": request.title
            },
            output_data=presentation.model_dump(),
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

        logger.info(f"Presentation created successfully: {content.id}")

        return PresentationResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=presentation,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Presentation validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Presentation generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate presentation: {str(e)}"
        )
