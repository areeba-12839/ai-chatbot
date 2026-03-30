from ai.chunker import split_into_chunks
from ai.embeddings import generate_embeddings
from ai.vector_store import store


def ingest_text(text: str) -> dict:
    """Process raw text: chunk it, embed it, and store in vector store."""
    if not text.strip():
        raise ValueError("Input text is empty.")

    store.clear()
    chunks = split_into_chunks(text)

    if not chunks:
        raise ValueError("Could not extract any meaningful content.")

    embeddings = generate_embeddings(chunks)
    store.build(chunks, embeddings)

    return {"chunks_created": len(chunks), "status": "success"}
