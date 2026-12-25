from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional

class ActivitySuggestionRequest(BaseModel):
    """Request model for activity suggestions."""
    context: Dict[str, Any] = Field(..., description="Context information for activity suggestions")
    provider: str = Field(default="openai", description="AI provider to use")

class ActivitySuggestionResponse(BaseModel):
    """Response model for activity suggestions."""
    suggestions: List[Dict[str, Any]] = Field(..., description="List of suggested activities")
    provider: str = Field(..., description="AI provider used for suggestions")

class AdaptationSuggestionRequest(BaseModel):
    """Request model for adaptation suggestions."""
    context: Dict[str, Any] = Field(..., description="Context information for adaptation suggestions")
    provider: str = Field(default="openai", description="AI provider to use")

class AdaptationSuggestionResponse(BaseModel):
    """Response model for adaptation suggestions."""
    adaptations: List[Dict[str, Any]] = Field(..., description="List of suggested adaptations")
    provider: str = Field(..., description="AI provider used for suggestions")

class LessonPlanReviewRequest(BaseModel):
    """Request model for lesson plan review."""
    lesson_plan: Dict[str, Any] = Field(..., description="Complete lesson plan to review")
    provider: str = Field(default="openai", description="AI provider to use")

class LessonPlanReviewResponse(BaseModel):
    """Response model for lesson plan review."""
    review: Dict[str, Any] = Field(..., description="Review feedback and suggestions")
    provider: str = Field(..., description="AI provider used for review")

class ChatRequest(BaseModel):
    """Request model for chat interactions."""
    messages: List[Dict[str, str]] = Field(..., description="List of chat messages")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Optional context information")
    provider: str = Field(default="openai", description="AI provider to use")

class ChatResponse(BaseModel):
    """Response model for chat interactions."""
    response: str = Field(..., description="AI response to the chat")
    provider: str = Field(..., description="AI provider used for chat")