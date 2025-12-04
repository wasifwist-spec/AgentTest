"""
Worksheet generation API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.worksheet import WorksheetGenerateRequest, WorksheetResponse
from src.services.modules.worksheet import worksheet_generator
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/worksheet", tags=["Worksheet Generator"])
logger = logging.getLogger(__name__)


async def get_current_educator_optional(
    db: AsyncSession = Depends(get_db)
) -> Optional[Educator]:
    """
    Get current educator, or create a test educator if auth is disabled.
    """
    if settings.DISABLE_AUTH:
        # For testing: use or create a test educator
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
        # Normal auth flow
        from fastapi.security import HTTPBearer
        security = HTTPBearer()
        credentials = await security(None)  # This will be injected by FastAPI
        return await get_current_educator(credentials=credentials, db=db)


@router.post("/generate", response_model=WorksheetResponse, status_code=status.HTTP_201_CREATED)
async def generate_worksheet(
    request: WorksheetGenerateRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a new worksheet.

    **Input modes:**
    1. **Topic-only mode**: Provide just a topic name (e.g., "cystic fibrosis")
       - System will automatically research the topic online
       - Gathers sufficient information to create quality questions

    2. **Detailed mode**: Provide comprehensive topic information
       - Use when you have specific content to cover
       - Paste lecture notes, textbook sections, etc.

    **Output structure:**
    - Topic overview (2-3 paragraphs)
    - 5 fill-in-the-blank questions with word bank
    - 5 multiple choice questions (4 choices each)
    - 3 open-ended questions with sample answers
    - Complete answer key with explanations

    **Storage:**
    - Check storage quota before generation
    - Average worksheet size: ~50-100KB

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        # Generate worksheet
        logger.info(f"Generating worksheet for educator {educator.id}")

        worksheet, ai_provider, ai_model, generation_time_ms = await worksheet_generator.generate(
            topic_input=request.topic_input,
            custom_title=request.title
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=worksheet.title,
            content_type=ContentType.WORKSHEET,
            status=ContentStatus.COMPLETED,
            input_data={
                "topic_input": request.topic_input,
                "custom_title": request.title
            },
            output_data=worksheet.model_dump(),
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
        )

        db.add(content)
        await db.commit()
        await db.refresh(content)

        # Update educator storage (rough estimate)
        import json
        estimated_size = len(json.dumps(content.output_data))
        educator.storage_used += estimated_size
        content.file_size_bytes = estimated_size
        await db.commit()

        logger.info(f"Worksheet created successfully: {content.id}")

        return WorksheetResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=worksheet,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Worksheet generation validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Worksheet generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate worksheet: {str(e)}"
        )
