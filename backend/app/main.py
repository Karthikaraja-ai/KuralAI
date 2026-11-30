"""
KuralAI FastAPI Application Server
Provides unified voice assistant, tutoring, translation, and language APIs.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .models.schemas import (
    ChatRequest,
    ChatResponse,
    TranslationRequest,
    TranslationResponse,
    TutorRequest,
    TutorResponse,
    HealthResponse
)
from .services.tutor_translator import assistant_engine
from .services.language import detect_language
from .services.ai_provider import AIProviderException, AIConfigurationException
from .db.session import init_db, save_turn, get_session_history

# Initialize database on startup
init_db()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Intelligent Voice-First AI Learning & Translation Companion for Indian Students"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse)
@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    provider_type = settings.resolved_provider
    if provider_type == "gemini":
        provider_name = f"Gemini API ({settings.GEMINI_MODEL})"
    elif provider_type == "openai":
        provider_name = f"OpenAI ({settings.OPENAI_MODEL})"
    else:
        provider_name = "Local High-Fidelity Demo Engine"

    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        app_name=settings.APP_NAME,
        is_demo_mode=settings.is_demo_mode,
        ai_provider=provider_name
    )

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    try:
        # Save user turn
        save_turn(
            session_id=req.session_id,
            role="user",
            content=req.message,
            intent=req.force_intent.value if req.force_intent else None,
            language=req.target_language.value
        )

        response = await assistant_engine.process_chat(req)

        # Save assistant turn
        save_turn(
            session_id=req.session_id,
            role="assistant",
            content=response.reply,
            intent=response.intent.value,
            language=response.response_language
        )

        return response
    except (AIProviderException, AIConfigurationException) as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating response: {str(e)}"
        )

@app.post("/api/translate", response_model=TranslationResponse)
async def translate_endpoint(req: TranslationRequest):
    try:
        return await assistant_engine.direct_translate(req)
    except (AIProviderException, AIConfigurationException) as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Translation error: {str(e)}"
        )

@app.post("/api/tutor", response_model=TutorResponse)
async def tutor_endpoint(req: TutorRequest):
    try:
        return await assistant_engine.direct_tutor(req)
    except (AIProviderException, AIConfigurationException) as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Tutor error: {str(e)}"
        )

@app.post("/api/detect-language")
async def detect_language_endpoint(data: dict):
    text = data.get("text", "")
    lang = detect_language(text)
    return {"detected_language": lang, "text": text}

@app.get("/api/history/{session_id}")
async def get_history_endpoint(session_id: str):
    history = get_session_history(session_id)
    return {"session_id": session_id, "history": history}
