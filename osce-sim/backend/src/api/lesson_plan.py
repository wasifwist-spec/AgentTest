"""
Lesson plan generation API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from src.config.database import get_db
from src.config.settings import settings
from src.schemas.lesson_plan import LessonPlanGenerateRequest, LessonPlanResponse
from src.services.modules.lesson_plan import lesson_plan_generator
from src.models.educator import Educator
from src.models.content import Content, ContentType, ContentStatus
from src.api.auth import get_current_educator
import logging

router = APIRouter(prefix="/lesson-plan", tags=["Lesson Plan Generator"])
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


@router.post("/generate", response_model=LessonPlanResponse, status_code=status.HTTP_201_CREATED)
async def generate_lesson_plan(
    request: LessonPlanGenerateRequest,
    educator: Educator = Depends(get_current_educator_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a comprehensive lesson plan.

    **Input modes:**
    1. **Topic-only mode**: Provide just a topic name (e.g., "photosynthesis")
       - System will automatically research the topic online
       - Gathers sufficient information to create quality lesson plan

    2. **Detailed mode**: Provide comprehensive topic information
       - Use when you have specific content to cover
       - Paste curriculum standards, learning materials, etc.

    **Output structure:**
    - Learning objectives (2-5)
    - Key concepts (3-8)
    - Materials needed
    - Opening/hook
    - Lecture content with video suggestions
    - Student engagement activities
    - Guided and independent practice
    - Closing/summary
    - Homework assignment
    - Assessment strategies
    - Differentiation tips

    **Optional parameters:**
    - grade_level: Target grade level (e.g., "9th grade", "High School")
    - duration: Lesson duration (e.g., "45 minutes", "1 hour")
    - title: Custom title (auto-generated if not provided)

    Requires authentication.
    """
    # Check storage quota
    if educator.is_storage_full:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Storage quota exceeded ({educator.storage_used}/{educator.storage_quota} bytes). Please delete old content."
        )

    try:
        # Generate lesson plan
        logger.info(f"Generating lesson plan for educator {educator.id}")

        lesson_plan, ai_provider, ai_model, generation_time_ms = await lesson_plan_generator.generate(
            topic_input=request.topic_input,
            custom_title=request.title,
            grade_level=request.grade_level,
            duration=request.duration
        )

        # Create content record
        content = Content(
            educator_id=educator.id,
            title=lesson_plan.title,
            content_type=ContentType.LESSON_PLAN,
            status=ContentStatus.COMPLETED,
            input_data={
                "topic_input": request.topic_input,
                "custom_title": request.title,
                "grade_level": request.grade_level,
                "duration": request.duration
            },
            output_data=lesson_plan.model_dump(),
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

        logger.info(f"Lesson plan created successfully: {content.id}")

        return LessonPlanResponse(
            id=content.id,
            title=content.title,
            content_type=content.content_type.value,
            status=content.status.value,
            output_data=lesson_plan,
            ai_provider=ai_provider,
            ai_model=ai_model,
            generation_time_ms=generation_time_ms,
            created_at=content.created_at,
        )

    except ValueError as e:
        logger.error(f"Lesson plan generation validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Lesson plan generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate lesson plan: {str(e)}"
        )
