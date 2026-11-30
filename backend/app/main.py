"""
KuralAI FastAPI Application Server
Provides unified voice assistant, tutoring, translation, authentication,
and persistent conversation history APIs.
"""
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .models.schemas import (
    ChatRequest,
    ChatResponse,
    TranslationRequest,
    TranslationResponse,
    TutorRequest,
    TutorResponse,
    HealthResponse,
    UserRegisterRequest,
    UserLoginRequest,
    AuthResponse,
    UserResponse,
    ConversationCreateRequest,
    ConversationUpdateRequest,
    ConversationSummary,
    ConversationDetailResponse,
    ConversationChatRequest,
    MessageResponse,
    ConversationTurn
)
from .services.tutor_translator import assistant_engine
from .services.language import detect_language
from .services.ai_provider import AIProviderException, AIConfigurationException
from .services.auth_security import hash_password, verify_password, create_access_token
from .services.auth_deps import get_current_user, get_optional_user
from .db.session import (
    init_db,
    save_turn,
    get_session_history,
    create_user,
    get_user_by_email,
    get_user_by_id,
    create_conversation,
    list_user_conversations,
    get_conversation,
    rename_conversation,
    delete_conversation,
    save_message,
    get_conversation_messages
)

# Initialize database on startup
init_db()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Intelligent Voice-First AI Learning & Translation Companion Platform for Indian Students"
)

# CORS Middleware
origins = settings.cors_origin_list
if not origins:
    origins = ["*"]
    allow_credentials = False
else:
    allow_credentials = True

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- SYSTEM & HEALTH ENDPOINTS ---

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

# --- AUTHENTICATION ENDPOINTS ---

@app.post("/api/auth/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(req: UserRegisterRequest):
    # Check if user already exists
    existing = get_user_by_email(req.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists. Please log in."
        )

    # Hash password securely
    hashed_pwd = hash_password(req.password)
    user_name = req.get_name() or "Student"
    new_user = create_user(email=req.email, name=user_name, hashed_password=hashed_pwd)
    if not new_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create user account. Please check your information."
        )

    token = create_access_token(user_id=new_user["id"], email=new_user["email"], name=new_user["name"])
    return AuthResponse(
        token=token,
        user=UserResponse(
            id=new_user["id"],
            name=new_user["name"],
            email=new_user["email"],
            created_at=new_user["created_at"]
        )
    )

@app.post("/api/auth/login", response_model=AuthResponse)
async def login(req: UserLoginRequest):
    user = get_user_by_email(req.email)
    if not user or not verify_password(req.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password. Please verify your credentials."
        )

    token = create_access_token(user_id=user["id"], email=user["email"], name=user["name"])
    return AuthResponse(
        token=token,
        user=UserResponse(
            id=user["id"],
            name=user["name"],
            email=user["email"],
            created_at=user["created_at"]
        )
    )

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_profile(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=current_user["id"],
        name=current_user["name"],
        email=current_user["email"],
        created_at=current_user.get("created_at")
    )

@app.post("/api/auth/logout")
async def logout():
    return {"status": "success", "message": "Logged out successfully."}

# --- PERSISTENT CONVERSATION ENDPOINTS ---

@app.get("/api/conversations", response_model=List[ConversationSummary])
async def list_conversations(
    q: Optional[str] = Query(None, description="Search term for conversation title or content"),
    current_user: dict = Depends(get_current_user)
):
    """Lists conversations for the authenticated user only."""
    convs = list_user_conversations(user_id=current_user["id"], search_query=q)
    return [ConversationSummary(**c) for c in convs]

@app.post("/api/conversations", response_model=ConversationSummary, status_code=status.HTTP_201_CREATED)
async def create_new_conversation(
    req: ConversationCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """Creates a new conversation thread for the authenticated user."""
    title = req.title.strip() if req.title and req.title.strip() else "New Conversation"
    conv = create_conversation(user_id=current_user["id"], title=title)
    return ConversationSummary(**conv)

@app.get("/api/conversations/{conv_id}", response_model=ConversationDetailResponse)
async def get_conversation_detail(
    conv_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Retrieves conversation messages. Enforces ownership: only owner can access."""
    conv = get_conversation(conv_id=conv_id, user_id=current_user["id"])
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )

    messages = get_conversation_messages(conversation_id=conv_id)
    return ConversationDetailResponse(
        id=conv["id"],
        user_id=conv["user_id"],
        title=conv["title"],
        created_at=conv["created_at"],
        updated_at=conv["updated_at"],
        messages=[MessageResponse(**m) for m in messages]
    )

@app.patch("/api/conversations/{conv_id}", response_model=ConversationSummary)
async def update_conversation_title(
    conv_id: str,
    req: ConversationUpdateRequest,
    current_user: dict = Depends(get_current_user)
):
    """Renames conversation. Enforces user ownership."""
    success = rename_conversation(conv_id=conv_id, user_id=current_user["id"], new_title=req.title)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )
    conv = get_conversation(conv_id=conv_id, user_id=current_user["id"])
    messages = get_conversation_messages(conversation_id=conv_id)
    return ConversationSummary(
        id=conv["id"],
        user_id=conv["user_id"],
        title=conv["title"],
        created_at=conv["created_at"],
        updated_at=conv["updated_at"],
        message_count=len(messages),
        last_message_at=messages[-1]["created_at"] if messages else None
    )

@app.delete("/api/conversations/{conv_id}", response_model=dict)
async def remove_conversation(
    conv_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Deletes conversation and messages. Enforces user ownership."""
    success = delete_conversation(conv_id=conv_id, user_id=current_user["id"])
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )
    return {"status": "deleted", "id": conv_id}

@app.post("/api/conversations/{conv_id}/chat", response_model=ChatResponse)
async def send_conversation_message(
    conv_id: str,
    req: ConversationChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Appends a message to a persistent conversation, retrieves previous context,
    invokes the active Kural AI provider, stores both turns, and updates title.
    """
    # 1. Enforce user ownership
    conv = get_conversation(conv_id=conv_id, user_id=current_user["id"])
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied."
        )

    # 2. Retrieve past messages for conversation context
    past_messages = get_conversation_messages(conversation_id=conv_id)
    history: List[ConversationTurn] = []
    for m in past_messages[-10:]:
        history.append(ConversationTurn(
            role=m["role"],
            content=m["content"],
            intent=m["intent"]
        ))

    # 3. Save user message to database
    save_message(
        conversation_id=conv_id,
        role="user",
        content=req.message,
        language=req.target_language.value
    )

    # 4. Generate AI response via assistant engine
    try:
        chat_req = ChatRequest(
            message=req.message,
            target_language=req.target_language,
            session_id=conv_id,
            conversation_history=history,
            force_intent=req.force_intent
        )
        ai_response = await assistant_engine.process_chat(chat_req)
        ai_response.conversation_id = conv_id
    except (AIProviderException, AIConfigurationException) as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating AI response: {str(e)}"
        )

    # 5. Save assistant response to database
    save_message(
        conversation_id=conv_id,
        role="assistant",
        content=ai_response.reply,
        intent=ai_response.intent.value if ai_response.intent else None,
        language=ai_response.response_language,
        audio_text=ai_response.audio_text,
        is_demo_mode=ai_response.is_demo_mode,
        steps=ai_response.steps,
        code_or_formula=ai_response.code_or_formula,
        everyday_example=ai_response.everyday_example,
        practice_question=ai_response.practice_question,
        follow_ups=ai_response.follow_up_suggestions
    )

    # 6. Auto-generate title if this was the first turn or default title
    if conv["title"] in ("New Conversation", "New Chat", "Untitled") or len(past_messages) == 0:
        words = req.message.strip().split()
        short_title = " ".join(words[:6])
        if len(short_title) > 40:
            short_title = short_title[:40].rstrip() + "..."
        rename_conversation(conv_id=conv_id, user_id=current_user["id"], new_title=short_title)

    return ai_response

# --- LEGACY CHAT ENDPOINT (BACKWARD COMPATIBLE) ---

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    try:
        save_turn(
            session_id=req.session_id,
            role="user",
            content=req.message,
            intent=req.force_intent.value if req.force_intent else None,
            language=req.target_language.value
        )

        response = await assistant_engine.process_chat(req)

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
