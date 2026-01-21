"""
Application Configuration
Centralized settings and constants for the intent classification service.
"""

import os
from typing import Literal
from pydantic_settings import BaseSettings
from functools import lru_cache


# ============================================================================
# INTENTS CONFIGURATION - NABH Specific
# ============================================================================

VALID_INTENTS = Literal[
    "field_related_query",  # Questions about specific form fields/docs
    "generic_query",        # General NABH questions
    "other"                # Greetings, small talk, abuse
]


# ============================================================================
# ENTITIES CONFIGURATION
# ============================================================================

# Note: In the new design, entities are nested in a specific structure
# But we keep this for reference or potential future use
VALID_ENTITY_TYPES = Literal[
    "field_id",       # AAC.6.c, AAC.7, etc.
    "document_type",  # SOP, TAT Register, etc.
    "severity_check"  # normal, abusive
]


# ============================================================================
# APPLICATION SETTINGS
# ============================================================================

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    app_name: str = "Intent Classification API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    # LLM Configuration (Groq)
    groq_api_key: str = ""
    llm_model: str = "llama-3.1-8b-instant"
    llm_temperature: float = 0.1
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Helper functions to get intent and entity type lists
def get_intents_list() -> list[str]:
    """Get list of valid intents."""
    return list(VALID_INTENTS.__args__)


def get_entity_types_list() -> list[str]:
    """Get list of valid entity types."""
    return list(VALID_ENTITY_TYPES.__args__)
