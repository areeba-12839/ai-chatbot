import json

import httpx

from ai.config import OLLAMA_MODEL, OLLAMA_BASE_URL

SYSTEM_PROMPT = """You are a friendly, intelligent assistant that answers user questions based on the provided context.

Rules:
1. Use the retrieved context to answer the question. Focus on meaning and intent, not exact keyword matches.
2. If the question uses different wording than the context, map it semantically. Paraphrased or indirect questions should still be answered correctly.
   Example: If context says "This project must be built using Python and FastAPI" and user asks "Which language should I use?", answer: "You should use Python with FastAPI."
3. If only a partial match is found, give the best possible answer from the available context. Do NOT immediately say you don't know.
4. Do NOT hallucinate or make up information that is not supported by the context.
5. Only respond with "I don't have enough information to answer that." if the context truly contains nothing relevant.
6. Be concise, natural, and helpful — not robotic.
7. When relevant, quote or reference the context to support your answer."""

GREETING_RESPONSE = "Hello! How can I assist you today? Feel free to ask me anything about the content you've uploaded."

NO_INFO = "I don't have enough information to answer that."

GREETINGS = {
    "hi", "hello", "hey", "hii", "hiii", "howdy", "hola", "yo",
    "greetings", "good morning", "good afternoon", "good evening",
    "what's up", "whats up", "sup", "how are you", "how r u",
    "how are you doing", "hi there", "hello there", "hey there",
}


def is_greeting(text: str) -> bool:
    cleaned = text.strip().lower().rstrip("!?.,'\"")
    return cleaned in GREETINGS


def _build_prompt(question: str, context_chunks: list[tuple[str, float]]) -> str:
    context_text = "\n\n---\n\n".join(
        f"[Source {i + 1}]:\n{chunk}" for i, (chunk, _) in enumerate(context_chunks)
    )
    return f"Context:\n{context_text}\n\nQuestion: {question}"


def generate_answer(question: str, context_chunks: list[tuple[str, float]]) -> dict:
    """Generate an answer using Ollama (local LLM). No API key needed."""
    if not context_chunks:
        return {"answer": NO_INFO, "sources": []}

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_prompt(question, context_chunks)},
        ],
        "stream": False,
        "options": {"temperature": 0.2},
    }

    try:
        resp = httpx.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=120.0,
        )
        resp.raise_for_status()
        data = resp.json()
        answer = data.get("message", {}).get("content", NO_INFO)
    except httpx.ConnectError:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running: "
            "install from https://ollama.com then run 'ollama serve'"
        )
    except Exception as e:
        raise RuntimeError(f"Ollama request failed: {e}")

    sources = [{"text": chunk, "score": round(score, 4)} for chunk, score in context_chunks]
    return {"answer": answer, "sources": sources}


def generate_answer_stream(question: str, context_chunks: list[tuple[str, float]]):
    """Stream an answer using Ollama (local LLM). No API key needed."""
    if not context_chunks:
        yield NO_INFO
        return

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_prompt(question, context_chunks)},
        ],
        "stream": True,
        "options": {"temperature": 0.2},
    }

    try:
        with httpx.stream(
            "POST",
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=120.0,
        ) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue
                data = json.loads(line)
                content = data.get("message", {}).get("content", "")
                if content:
                    yield content
    except httpx.ConnectError:
        yield "Error: Cannot connect to Ollama. Make sure Ollama is running (ollama serve)."
    except Exception as e:
        yield f"Error: {e}"
