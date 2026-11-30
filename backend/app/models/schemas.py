from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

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
