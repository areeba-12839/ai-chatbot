from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.ingest import router as ingest_router
from routes.ask import router as ask_router

app = FastAPI(title="Smart AI Support Assistant", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest_router, prefix="/ingest", tags=["Ingest"])
app.include_router(ask_router, prefix="/ask", tags=["Ask"])


@app.get("/health")
async def health():
    return {"status": "ok"}
