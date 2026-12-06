#!/usr/bin/env python3
"""
Prompt Loader for PixelMart (Phase 4)
Loads operational prompts and long-review chain instructions from prompts/
without duplicating prompt text in Python code.
"""

from __future__ import annotations

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"

PROMPT_FILES: dict[str, str] = {
    "cleaning": "01_cleaning.txt",
    "classification": "02_classification.txt",
    "extraction": "03_extraction.txt",
    "counting": "04_counting.txt",
    "ranking": "05_ranking.txt",
    "reply": "06_reply.txt",
    "long_review_chain": "long_review_chain.txt",
}

REQUIRED_PLACEHOLDERS: dict[str, list[str]] = {
    "cleaning": ["review_id", "review_text", "review_date"],
    "classification": ["review_id", "cleaned_text", "category_taxonomy"],
    "extraction": ["review_id", "cleaned_text", "classification_result", "review_metadata"],
    "counting": ["extracted_complaints", "review_metadata", "category_taxonomy"],
    "ranking": ["verified_counts", "total_reviews", "period_information"],
    "reply": [
        "review_id",
        "cleaned_review",
        "verified_complaint",
        "available_order_information",
        "brand_tone",
    ],
}


def load_prompt(name: str) -> str:
    """Load a prompt file by logical name (e.g., 'cleaning') or filename."""
    filename = PROMPT_FILES.get(name, name)
    path = PROMPTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


def render_prompt(name: str, variables: dict[str, str]) -> str:
    """
    Safely replace {placeholder} tokens in a loaded prompt without
    re-substituting inside replacement values or altering unrelated text.
    """
    template = load_prompt(name)
    required = REQUIRED_PLACEHOLDERS.get(name, [])
    missing = [key for key in required if key not in variables]
    if missing:
        raise ValueError(f"Missing required placeholder(s) for '{name}': {missing}")

    # Verify template actually contains expected placeholders
    for key in required:
        if f"{{{key}}}" not in template:
            raise ValueError(f"Template '{name}' is missing placeholder '{{{key}}}'")

    pattern = re.compile(r"\{(" + "|".join(re.escape(k) for k in variables.keys()) + r")\}")
    return pattern.sub(lambda m: str(variables[m.group(1)]), template)
