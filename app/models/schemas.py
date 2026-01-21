"""
Pydantic Schemas
Data models for API requests, responses, and LLM structured output.
"""

from typing import Literal
from pydantic import BaseModel, Field


# ============================================================================
# LLM STRUCTURED OUTPUT MODELS
# ============================================================================

class NABHEntities(BaseModel):
    """Container for NABH-specific entities."""
    field_id: str | None = Field(
        default=None,
        description="The specific NABH standard code (e.g., AAC.6.c) or 'CURRENT_CONTEXT'"
    )
    document_type: str | None = Field(
        default=None,
        description="Type of document mentioned (e.g., SOP, Policy)"
    )
    severity_check: Literal["normal", "abusive"] = Field(
        default="normal",
        description="Check for abusive language"
    )
    other_type: Literal["intro", "abusive", "off_topic", "null"] = Field(
        default="null",
        description="Sub-classification for 'other' intent"
    )


class IntentAndEntities(BaseModel):
    """Structured output for intent classification and entity extraction."""
    intent: Literal["field_related_query", "generic_query", "other"] = Field(
        description="The classified intent of the user message"
    )
    entities: NABHEntities = Field(
        default_factory=NABHEntities,
        description="Extracted entities for NABH context"
    )
    reasoning: str = Field(
        description="Brief explanation of why this intent was chosen"
    )
    original_text: str = Field(
        default="",
        description="The original user input text"
    )


# ============================================================================
# API REQUEST/RESPONSE MODELS
# ============================================================================

class UserInput(BaseModel):
    """Request model for the classification endpoint."""
    text: str = Field(
        ...,
        min_length=1,
        description="The user message to classify"
    )


class ClassificationResponse(BaseModel):
    """Response model for the classification endpoint."""
    success: bool
    data: IntentAndEntities | None = None
    error: str | None = None
    processing_time: float | None = Field(
        default=None,
        description="Time taken to process request in seconds"
    )
    response_message: str | None = Field(
        default=None,
        description="Hardcoded response message for specific intents"
    )


class BatchClassificationResponse(BaseModel):
    """Response model for batch classification endpoint."""
    results: list[ClassificationResponse]
