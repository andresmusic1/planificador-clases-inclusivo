from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

class AIService(ABC):
    """
    Abstract base class for AI service providers.
    All AI service implementations should inherit from this class.
    """
    
    @abstractmethod
    async def suggest_activities(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate activity suggestions based on the provided context.
        
        Args:
            context: Dictionary containing context information for suggestions
                    (e.g., subject area, grade level, objectives, etc.)
        
        Returns:
            List of suggested activities as dictionaries
        """
        pass
    
    @abstractmethod
    async def suggest_adaptations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate UDL adaptation suggestions based on the provided context.
        
        Args:
            context: Dictionary containing context information for adaptations
                    (e.g., student profiles, activity details, etc.)
        
        Returns:
            List of suggested adaptations as dictionaries
        """
        pass
    
    @abstractmethod
    async def review_lesson_plan(self, lesson_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Review a complete lesson plan and provide feedback.
        
        Args:
            lesson_plan: Dictionary containing the complete lesson plan
        
        Returns:
            Dictionary with review feedback and suggestions
        """
        pass
    
    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]], context: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a response to a chat message with optional context.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            context: Optional dictionary with additional context information
        
        Returns:
            String containing the AI response
        """
        pass