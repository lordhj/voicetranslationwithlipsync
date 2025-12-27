from fastapi import FastAPI
from app.api import upload, process, media


app = FastAPI(title="Voice Translation + Lip Sync")

app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(process.router, prefix="/process", tags=["Process"])
app.include_router(media.router, prefix="/media", tags=["Media"])
