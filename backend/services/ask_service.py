from ai.config import TOP_K, SIMILARITY_THRESHOLD
from ai.embeddings import generate_embeddings
from ai.llm import (
    generate_answer,
    generate_answer_stream,
    is_greeting,
    GREETING_RESPONSE,
)
from ai.vector_store import store

NO_CONTENT_MSG = "No content has been ingested yet. Please upload or paste content first."
LOW_CONFIDENCE_MSG = "I don't have enough information to answer that."


def answer_question(question: str) -> dict:
    """Retrieve relevant chunks, apply confidence filter, and generate an answer."""
    if is_greeting(question):
        return {"answer": GREETING_RESPONSE, "sources": []}

    if not store.is_ready():
        return {"answer": NO_CONTENT_MSG, "sources": []}

    query_embedding = generate_embeddings([question])
    relevant_chunks = store.search(
        query_embedding, top_k=TOP_K, threshold=SIMILARITY_THRESHOLD
    )

    if not relevant_chunks:
        return {"answer": LOW_CONFIDENCE_MSG, "sources": []}

    return generate_answer(question, relevant_chunks)


def answer_question_stream(question: str):
    """Retrieve relevant chunks, apply confidence filter, and stream an answer."""
    if is_greeting(question):
        yield GREETING_RESPONSE
        return

    if not store.is_ready():
        yield NO_CONTENT_MSG
        return

    query_embedding = generate_embeddings([question])
    relevant_chunks = store.search(
        query_embedding, top_k=TOP_K, threshold=SIMILARITY_THRESHOLD
    )

    if not relevant_chunks:
        yield LOW_CONFIDENCE_MSG
        return

    yield from generate_answer_stream(question, relevant_chunks)
