from fastapi import APIRouter, Depends, BackgroundTasks
from typing import Dict, List, Any, Optional
import logging

from app.core.dependencies import get_current_user
from app.core.exceptions import ServiceUnavailableError
from app.models.user import User
from app.services.ai.factory import AIServiceFactory
from app.models.ai_models import (
    ActivitySuggestionRequest,
    ActivitySuggestionResponse,
    AdaptationSuggestionRequest,
    AdaptationSuggestionResponse,
    LessonPlanReviewRequest,
    LessonPlanReviewResponse,
    ChatRequest,
    ChatResponse
)

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/suggest-activities", response_model=ActivitySuggestionResponse)
async def suggest_activities(
    request: ActivitySuggestionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate activity suggestions based on the provided context.
    """
    try:
        # Get the AI service (defaults to OpenAI with fallback)
        ai_service = await AIServiceFactory.get_service(request.provider)
        
        # Get suggestions from the AI service
        suggestions = await ai_service.suggest_activities(request.context)
        
        return ActivitySuggestionResponse(
            suggestions=suggestions,
            provider=request.provider
        )
    except Exception as e:
        # El proveedor de IA falló: se registra el detalle interno y se
        # expone un 503 con un mensaje claro (sin traceback al cliente)
        logger.error(f"Error generating activity suggestions: {str(e)}")
        raise ServiceUnavailableError(
            "El servicio de IA no está disponible en este momento. Inténtelo de nuevo más tarde."
        ) from e


@router.post("/suggest-adaptations", response_model=AdaptationSuggestionResponse)
async def suggest_adaptations(
    request: AdaptationSuggestionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate UDL adaptation suggestions based on the provided context.
    """
    try:
        # Get the AI service (defaults to OpenAI with fallback)
        ai_service = await AIServiceFactory.get_service(request.provider)
        
        # Get adaptation suggestions from the AI service
        suggestions = await ai_service.suggest_adaptations(request.context)
        
        return AdaptationSuggestionResponse(
            adaptations=suggestions,
            provider=request.provider
        )
    except Exception as e:
        logger.error(f"Error generating adaptation suggestions: {str(e)}")
        raise ServiceUnavailableError(
            "El servicio de IA no está disponible en este momento. Inténtelo de nuevo más tarde."
        ) from e

@router.post("/review-plan", response_model=LessonPlanReviewResponse)
async def review_lesson_plan(
    request: LessonPlanReviewRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Review a complete lesson plan and provide feedback.
    """
    try:
        # Get the AI service (defaults to OpenAI with fallback)
        ai_service = await AIServiceFactory.get_service(request.provider)
        
        # Get review feedback from the AI service
        review = await ai_service.review_lesson_plan(request.lesson_plan)
        
        return LessonPlanReviewResponse(
            review=review,
            provider=request.provider
        )
    except Exception as e:
        logger.error(f"Error reviewing lesson plan: {str(e)}")
        raise ServiceUnavailableError(
            "El servicio de IA no está disponible en este momento. Inténtelo de nuevo más tarde."
        ) from e

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """
    Generate a response to a chat message with optional context.
    """
    try:
        # Get the AI service (defaults to OpenAI with fallback)
        ai_service = await AIServiceFactory.get_service(request.provider)
        
        # Get chat response from the AI service
        response = await ai_service.chat(request.messages, request.context)
        
        # Log chat interaction in background to avoid blocking
        background_tasks.add_task(
            log_chat_interaction,
            user_id=current_user.id,
            messages=request.messages,
            response=response
        )
        
        return ChatResponse(
            response=response,
            provider=request.provider
        )
    except Exception as e:
        logger.error(f"Error generating chat response: {str(e)}")
        raise ServiceUnavailableError(
            "El servicio de IA no está disponible en este momento. Inténtelo de nuevo más tarde."
        ) from e

async def log_chat_interaction(user_id: str, messages: List[Dict[str, str]], response: str):
    """
    Log chat interactions for analytics and improvement.
    This runs in the background to avoid blocking the response.
    """
    try:
        # In a real implementation, this would store the interaction in a database
        logger.info(f"Chat interaction logged for user {user_id}")
    except Exception as e:
        logger.error(f"Error logging chat interaction: {str(e)}")