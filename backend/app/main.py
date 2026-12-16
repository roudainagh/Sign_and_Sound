
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.routers import speechToText
from app.services import asrspeech


@asynccontextmanager
async def lifespan(app: FastAPI):
    asrspeech.load_model()
    yield


app = FastAPI(
    title="Sign & Sound API",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Speech to Text router
app.include_router(speechToText.router)


# Health check
@app.get("/health")
def health():
    return {
        "status": "ok",
        "asr_loaded": asrspeech.is_loaded(),
        "asr_error": asrspeech.last_error(),
    }


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Sign & Sound API",
        "docs": "/docs"
    }
