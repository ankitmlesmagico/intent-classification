"""Core package - LLM chain and prompt configuration."""

from app.core.chain import ClassificationChain
from app.core.prompts import SYSTEM_PROMPT, USER_PROMPT

__all__ = [
    "ClassificationChain",
    "SYSTEM_PROMPT",
    "USER_PROMPT",
]
