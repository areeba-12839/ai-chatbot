from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from services.ingest_service import ingest_text
from utils.file_parser import extract_text_from_file

router = APIRouter()


@router.post("")
async def ingest(
    text: str | None = Form(None),
    file: UploadFile | None = File(None),
):
    """Ingest content via raw text or file upload."""
    try:
        content = ""

        if file and file.filename:
            content = await extract_text_from_file(file)
        elif text:
            content = text
        else:
            raise HTTPException(
                status_code=400,
                detail="No content provided. Send text or upload a file (PDF, DOCX, PPTX, TXT, CSV, MD).",
            )

        if not content.strip():
            raise HTTPException(status_code=400, detail="Provided content is empty.")

        result = ingest_text(content)
        return {
            "message": "Content ingested successfully.",
            "chunks_created": result["chunks_created"],
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
