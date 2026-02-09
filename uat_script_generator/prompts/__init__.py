"""
Package de prompts pour l'application UAT Script Generator
"""

from .system_prompt import (
    SYSTEM_PROMPT,
    get_generation_prompt,
    get_batch_generation_prompt
)

__all__ = [
    'SYSTEM_PROMPT',
    'get_generation_prompt',
    'get_batch_generation_prompt'
]
