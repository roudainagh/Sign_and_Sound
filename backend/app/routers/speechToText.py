
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.agents.speech_to_text_agent import speech_to_text_agent

router = APIRouter(
    prefix="/api/speech",
    tags=["speech-to-text"]
)


@router.post("/transcribe")
def transcribe(file: UploadFile = File(...)):

    try:
        audio_data = file.file.read()

        result = speech_to_text_agent.transcribe(
            audio_data=audio_data,
            filename=file.filename or ""
        )

        return result

    except OverflowError as e:
        raise HTTPException(status_code=413, detail=str(e))

    except TimeoutError as e:
        raise HTTPException(status_code=408, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur de l'agent Speech-to-Text : {e}"
        )

    finally:
        file.file.close()
