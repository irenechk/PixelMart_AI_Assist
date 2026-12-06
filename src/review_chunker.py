#!/usr/bin/env python3
"""
Sentence-Aware Long-Review Chunker for PixelMart (Phase 4)
Implements the design in docs/Long_Review_Processing.md and prompts/long_review_chain.txt.

Limitations:
- Sentence splitting uses punctuation heuristics (., !, ?) and paragraph breaks;
  abbreviations ending with a period (e.g., 'Rs.') may occasionally split if followed
  by a capital letter.
- Designed for reviews up to 300 words; longer texts still work but produce more chunks.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n\s*\n+")


@dataclass
class ReviewChunk:
    review_id: str
    chunk_id: str
    chunk_index: int
    total_chunks: int
    chunk_text: str
    overlap_context: str
    review_date: str
    is_sale_week: bool
    sale_event: str

    def to_dict(self) -> dict:
        return {
            "review_id": self.review_id,
            "chunk_id": self.chunk_id,
            "chunk_index": self.chunk_index,
            "total_chunks": self.total_chunks,
            "chunk_text": self.chunk_text,
            "overlap_context": self.overlap_context,
            "review_date": self.review_date,
            "is_sale_week": self.is_sale_week,
            "sale_event": self.sale_event,
        }


def split_sentences(text: str) -> list[str]:
    """Split text at sentence boundaries and paragraph breaks without losing text."""
    parts = [p.strip() for p in SENTENCE_SPLIT_RE.split(text.strip()) if p.strip()]
    return parts if parts else [text.strip()]


def chunk_review(
    review_id: str,
    review_text: str,
    review_date: str,
    is_sale_week: bool,
    sale_event: str = "",
    max_direct_words: int = 120,
    target_chunk_words: int = 90,
    overlap_sentences: int = 1,
) -> list[ReviewChunk]:
    """
    Split reviews > max_direct_words into sentence-safe chunks with configurable overlap.
    Short reviews (<= max_direct_words) remain a single chunk.
    """
    clean_text = review_text.strip()
    total_words = len(clean_text.split())

    if total_words <= max_direct_words:
        return [
            ReviewChunk(
                review_id=review_id,
                chunk_id=f"{review_id}-C1",
                chunk_index=1,
                total_chunks=1,
                chunk_text=clean_text,
                overlap_context="",
                review_date=review_date,
                is_sale_week=is_sale_week,
                sale_event=sale_event,
            )
        ]

    sentences = split_sentences(clean_text)
    raw_groups: list[list[str]] = []
    current_group: list[str] = []
    current_words = 0

    for sent in sentences:
        sent_words = len(sent.split())
        if current_group and (current_words + sent_words > target_chunk_words):
            raw_groups.append(current_group)
            current_group = [sent]
            current_words = sent_words
        else:
            current_group.append(sent)
            current_words += sent_words

    if current_group:
        raw_groups.append(current_group)

    total_chunks = len(raw_groups)
    chunks: list[ReviewChunk] = []
    for idx, group in enumerate(raw_groups, start=1):
        overlap = ""
        if idx > 1 and overlap_sentences > 0:
            prev_group = raw_groups[idx - 2]
            overlap = " ".join(prev_group[-overlap_sentences:])

        chunks.append(
            ReviewChunk(
                review_id=review_id,
                chunk_id=f"{review_id}-C{idx}",
                chunk_index=idx,
                total_chunks=total_chunks,
                chunk_text=" ".join(group),
                overlap_context=overlap,
                review_date=review_date,
                is_sale_week=is_sale_week,
                sale_event=sale_event,
            )
        )

    return chunks


def reconstruct_review(chunks: list[ReviewChunk]) -> str:
    """Reconstruct review text from ordered chunks (excluding overlap_context)."""
    ordered = sorted(chunks, key=lambda c: c.chunk_index)
    return " ".join(c.chunk_text.strip() for c in ordered if c.chunk_text.strip())
