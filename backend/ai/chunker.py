import re

from ai.config import CHUNK_SIZE, CHUNK_OVERLAP


def split_into_chunks(text: str) -> list[str]:
    """Split text into chunks using semantic boundaries first, then word limits.

    Strategy:
    1. Split on natural boundaries (double newlines, Q&A patterns, numbered items)
    2. If a section is still too large, split it further by word count with overlap
    3. If sections are too small, merge adjacent ones up to CHUNK_SIZE
    """
    if not text.strip():
        return []

    sections = _split_on_boundaries(text)
    chunks = _merge_and_split_sections(sections)

    return [c for c in chunks if c.strip()]


def _split_on_boundaries(text: str) -> list[str]:
    """Split text on natural semantic boundaries."""
    # Try Q&A pattern first (most specific)
    qa_parts = re.split(r"(?=\nQ:\s)", text)
    if len(qa_parts) > 1:
        return [p.strip() for p in qa_parts if p.strip()]

    # Try double newlines (paragraph breaks)
    para_parts = re.split(r"\n\s*\n", text)
    if len(para_parts) > 1:
        return [p.strip() for p in para_parts if p.strip()]

    # Try numbered lists or bullet points
    list_parts = re.split(r"(?=\n\d+[\.\)]\s)|(?=\n[-*]\s)", text)
    if len(list_parts) > 1:
        return [p.strip() for p in list_parts if p.strip()]

    # No boundaries found — return as-is for word-level splitting
    return [text.strip()]


def _merge_and_split_sections(sections: list[str]) -> list[str]:
    """Merge small sections together, split large ones by word count."""
    max_chunk_words = CHUNK_SIZE
    min_chunk_words = 20

    chunks: list[str] = []
    buffer: list[str] = []
    buffer_word_count = 0

    for section in sections:
        section_words = len(section.split())

        if section_words > max_chunk_words:
            if buffer:
                chunks.append("\n\n".join(buffer))
                buffer = []
                buffer_word_count = 0
            chunks.extend(_split_by_words(section))
        elif buffer_word_count + section_words > max_chunk_words:
            chunks.append("\n\n".join(buffer))
            buffer = [section]
            buffer_word_count = section_words
        else:
            buffer.append(section)
            buffer_word_count += section_words

    if buffer:
        chunks.append("\n\n".join(buffer))

    # If we still ended up with just 1 chunk and it has multiple sentences,
    # split by sentences as a last resort
    if len(chunks) == 1 and len(chunks[0].split()) > min_chunk_words * 3:
        sentence_chunks = _split_by_sentences(chunks[0])
        if len(sentence_chunks) > 1:
            return sentence_chunks

    return chunks


def _split_by_sentences(text: str) -> list[str]:
    """Split text into groups of 2-3 sentences for finer granularity."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if len(sentences) <= 2:
        return [text]

    chunks = []
    group_size = 3
    for i in range(0, len(sentences), group_size):
        chunk = " ".join(sentences[i : i + group_size])
        if chunk.strip():
            chunks.append(chunk.strip())
    return chunks


def _split_by_words(text: str) -> list[str]:
    """Fallback: split a large section by word count with overlap."""
    words = text.split()
    chunks: list[str] = []
    start = 0

    while start < len(words):
        end = start + CHUNK_SIZE
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk.strip())
        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks
