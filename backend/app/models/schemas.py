from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr

class LanguageCode(str, Enum):
    AUTO = "auto"
    ENGLISH = "en"
    TAMIL = "ta"
    TANGLISH = "tanglish"

class IntentType(str, Enum):
    TUTOR = "tutor"
    TRANSLATE = "translate"
    GENERAL = "general"
    FOLLOW_UP = "follow_up"

class ConversationTurn(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str
    intent: Optional[IntentType] = None
    language: Optional[str] = None

# --- AUTH SCHEMAS ---

class UserRegisterRequest(BaseModel):
    name: Optional[str] = None
    full_name: Optional[str] = None
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)

    def get_name(self) -> str:
        return (self.full_name or self.name or "").strip()

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    full_name: Optional[str] = None
    email: str
    created_at: Optional[str] = None

    def __init__(self, **data):
        if "name" in data and "full_name" not in data:
            data["full_name"] = data["name"]
        elif "full_name" in data and "name" not in data:
            data["name"] = data["full_name"]
        super().__init__(**data)

class AuthResponse(BaseModel):
    token: str
    access_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse

    def __init__(self, **data):
        if "token" in data and "access_token" not in data:
            data["access_token"] = data["token"]
        elif "access_token" in data and "token" not in data:
            data["token"] = data["access_token"]
        super().__init__(**data)

# --- CONVERSATION SCHEMAS ---

class ConversationCreateRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=150)

class ConversationUpdateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)

class ConversationSummary(BaseModel):
    id: str
    user_id: int
    title: str
    created_at: str
    updated_at: str
    message_count: int = 0
    last_message_at: Optional[str] = None

class MessageResponse(BaseModel):
    id: int
    conversation_id: str
    role: str
    content: str
    intent: Optional[str] = None
    language: Optional[str] = None
    audio_text: Optional[str] = None
    is_demo_mode: bool = False
    steps: Optional[List[str]] = Field(default_factory=list)
    code_or_formula: Optional[str] = None
    everyday_example: Optional[str] = None
    practice_question: Optional[str] = None
    follow_ups: List[str] = Field(default_factory=list)
    follow_up_suggestions: List[str] = Field(default_factory=list)
    created_at: str

    def __init__(self, **data):
        if "follow_ups" in data and not data.get("follow_up_suggestions"):
            data["follow_up_suggestions"] = data["follow_ups"]
        elif "follow_up_suggestions" in data and not data.get("follow_ups"):
            data["follow_ups"] = data["follow_up_suggestions"]
        super().__init__(**data)

class ConversationDetailResponse(BaseModel):
    id: str
    user_id: int
    title: str
    created_at: str
    updated_at: str
    messages: List[MessageResponse]

class ConversationChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    target_language: LanguageCode = LanguageCode.AUTO
    force_intent: Optional[IntentType] = None

# --- LEGACY CHAT SCHEMAS ---

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Student's message or query")
    target_language: LanguageCode = Field(default=LanguageCode.AUTO, description="Desired response language")
    session_id: Optional[str] = Field(default="default-session", description="Unique conversation session ID")
    conversation_history: Optional[List[ConversationTurn]] = Field(default=[], description="Recent conversation turns")
    force_intent: Optional[IntentType] = Field(default=None, description="Explicit intent override if user chose a specific tool")

class ChatResponse(BaseModel):
    reply: str
    audio_text: str = Field(..., description="Speech synthesis optimized text (clean punctuation, speech friendly)")
    intent: IntentType
    detected_language: str
    response_language: str
    is_demo_mode: bool
    everyday_example: Optional[str] = None
    steps: Optional[List[str]] = None
    code_or_formula: Optional[str] = None
    practice_question: Optional[str] = None
    follow_up_suggestions: List[str] = Field(default_factory=list)
    conversation_id: Optional[str] = None

class TranslationRequest(BaseModel):
    text: str = Field(..., min_length=1)
    source_language: LanguageCode = LanguageCode.AUTO
    target_language: LanguageCode = LanguageCode.TAMIL

class TranslationResponse(BaseModel):
    original_text: str
    translated_text: str
    detected_source: str
    target_language: str
    audio_text: str
    pronunciation_guide: Optional[str] = None
    technical_terms_preserved: List[str] = Field(default_factory=list)
    is_demo_mode: bool

class TutorRequest(BaseModel):
    query: str = Field(..., min_length=1)
    language: LanguageCode = LanguageCode.AUTO
    subject: Optional[str] = None

class TutorResponse(BaseModel):
    concept: str
    explanation: str
    everyday_example: str
    steps: List[str] = Field(default_factory=list)
    code_or_formula: Optional[str] = None
    practice_question: Optional[str] = None
    response_language: str
    follow_up_suggestions: List[str] = Field(default_factory=list)
    is_demo_mode: bool

class HealthResponse(BaseModel):
    status: str
    version: str
    app_name: str
    is_demo_mode: bool
    ai_provider: str
