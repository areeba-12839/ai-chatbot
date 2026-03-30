from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from services.ask_service import answer_question, answer_question_stream

router = APIRouter()


class AskRequest(BaseModel):
    question: str
    stream: bool = False


@router.post("")
async def ask(request: AskRequest):
    """Ask a question against the ingested content."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        if request.stream:
            return StreamingResponse(
                answer_question_stream(request.question),
                media_type="text/plain",
            )
        result = answer_question(request.question)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate answer: {str(e)}")
