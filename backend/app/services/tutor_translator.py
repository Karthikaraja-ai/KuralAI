"""
Unified Tutor & Translator Assistant Engine for KuralAI.
Combines language intelligence, intent classification, and AI provider routing.
"""
from typing import Dict, Any, List, Optional
from ..models.schemas import (
    ChatRequest,
    ChatResponse,
    TranslationRequest,
    TranslationResponse,
    TutorRequest,
    TutorResponse,
    IntentType,
    LanguageCode
)
from .language import detect_language, resolve_target_language, prepare_speech_text
from .intent import classify_intent
from .ai_provider import get_ai_provider

class UnifiedAssistantEngine:
    @property
    def provider(self):
        return get_ai_provider()

    async def process_chat(self, req: ChatRequest) -> ChatResponse:
        detected_lang = detect_language(req.message)
        target_lang = resolve_target_language(req.target_language.value, req.message)
        
        # Determine intent: explicit override or inferred
        if req.force_intent:
            intent = req.force_intent
        else:
            intent = classify_intent(req.message, req.conversation_history)

        # Generate response using active AI provider
        result = await self.provider.generate_response(
            message=req.message,
            intent=intent,
            target_language=target_lang,
            detected_language=detected_lang,
            history=req.conversation_history
        )

        reply_text = result.get("reply", "")
        audio_text = result.get("audio_text") or prepare_speech_text(reply_text, target_lang)

        return ChatResponse(
            reply=reply_text,
            audio_text=audio_text,
            intent=intent,
            detected_language=detected_lang,
            response_language=target_lang,
            is_demo_mode=result.get("is_demo_mode", False),
            everyday_example=result.get("everyday_example"),
            steps=result.get("steps"),
            code_or_formula=result.get("code_or_formula"),
            practice_question=result.get("practice_question"),
            follow_up_suggestions=result.get("follow_up_suggestions", [])
        )

    async def direct_translate(self, req: TranslationRequest) -> TranslationResponse:
        detected_source = detect_language(req.text) if req.source_language == LanguageCode.AUTO else req.source_language.value
        target_lang = req.target_language.value if req.target_language != LanguageCode.AUTO else ("ta" if detected_source == "en" else "en")

        result = await self.provider.generate_response(
            message=f"Translate the following text accurately into {target_lang.upper()}:\n\n\"{req.text}\"",
            intent=IntentType.TRANSLATE,
            target_language=target_lang,
            detected_language=detected_source
        )

        translated = result.get("reply", req.text)
        # Extract clean translation if wrapped
        clean_text = translated
        if "Translation (" in translated and ":**" in translated:
            parts = translated.split(":**", 1)
            if len(parts) > 1:
                clean_text = parts[1].strip()

        audio_text = prepare_speech_text(clean_text, target_lang)

        return TranslationResponse(
            original_text=req.text,
            translated_text=clean_text,
            detected_source=detected_source,
            target_language=target_lang,
            audio_text=audio_text,
            is_demo_mode=result.get("is_demo_mode", False)
        )

    async def direct_tutor(self, req: TutorRequest) -> TutorResponse:
        detected_lang = detect_language(req.query)
        target_lang = resolve_target_language(req.language.value, req.query)

        result = await self.provider.generate_response(
            message=req.query,
            intent=IntentType.TUTOR,
            target_language=target_lang,
            detected_language=detected_lang
        )

        return TutorResponse(
            concept=result.get("concept", "Academic Concept"),
            explanation=result.get("reply", ""),
            everyday_example=result.get("everyday_example", ""),
            steps=result.get("steps", []),
            code_or_formula=result.get("code_or_formula"),
            practice_question=result.get("practice_question"),
            response_language=target_lang,
            follow_up_suggestions=result.get("follow_up_suggestions", []),
            is_demo_mode=result.get("is_demo_mode", False)
        )

assistant_engine = UnifiedAssistantEngine()
