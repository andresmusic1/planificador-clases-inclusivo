import logging
from typing import Dict, Optional

from app.core.config import settings
from app.services.ai.base import AIService
from app.services.ai.openai_service import OpenAIService
from app.services.ai.fallback_service import FallbackAIService

logger = logging.getLogger(__name__)

class AIServiceFactory:
    """
    Factory class for creating and managing AI service instances.
    """
    
    _instances: Dict[str, AIService] = {}
    
    @classmethod
    async def get_service(cls, provider: str = "openai") -> AIService:
        """
        Get an instance of the specified AI service provider.
        Falls back to the fallback service if the requested provider is unavailable.
        
        Args:
            provider: The name of the AI service provider to use
        
        Returns:
            An instance of AIService
        """
        # Always return the fallback service if no API key is configured
        if provider == "openai" and not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API key not configured, using fallback service")
            return cls._get_fallback_service()
        
        # Try to get or create the requested service
        if provider not in cls._instances:
            try:
                if provider == "openai":
                    cls._instances[provider] = OpenAIService()
                else:
                    logger.warning(f"Unknown AI provider '{provider}', using fallback service")
                    return cls._get_fallback_service()
            except Exception as e:
                logger.error(f"Error creating AI service for provider '{provider}': {str(e)}")
                return cls._get_fallback_service()
        
        return cls._instances[provider]
    
    @classmethod
    def _get_fallback_service(cls) -> AIService:
        """
        Get an instance of the fallback AI service.
        
        Returns:
            An instance of FallbackAIService
        """
        if "fallback" not in cls._instances:
            cls._instances["fallback"] = FallbackAIService()
        
        return cls._instances["fallback"]