import mimetypes

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.graph import run_classification
from app.schemas import ClassifyResponse

load_dotenv()

app = FastAPI(title="DR Severity Classifier (LangGraph + Gemini)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static", html=True), name="static")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"message": "API is running. Open /static/index.html for the upload UI."}


@app.post("/classify", response_model=ClassifyResponse)
async def classify(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    image_bytes = await file.read()
    mime_type = file.content_type or mimetypes.guess_type(file.filename or "")[0] or "image/jpeg"

    try:
        result = run_classification(image_bytes, mime_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Classification failed: {exc}")

    return ClassifyResponse(**result)
