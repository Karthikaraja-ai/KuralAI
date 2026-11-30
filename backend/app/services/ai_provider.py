"""
AI Provider Interface and Implementations for KuralAI.
Supports Gemini, OpenAI-compatible APIs, and local Demonstration Engine.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import os
import httpx
from ..config import settings
from ..models.schemas import IntentType, ConversationTurn
from .demo_engine import handle_demo_translation, handle_demo_tutor, handle_demo_general
from .language import prepare_speech_text

SYSTEM_PROMPT = """You are Kural, a friendly, intelligent, and patient AI learning companion designed for Indian college and university students.
You have two core capabilities seamlessly combined:
1. AI Tutor: Explain complex academic topics (Computer Science, Math, ML, DSA, Electronics) using simple terms, step-by-step logic, and relatable everyday Indian examples (like Google Maps, cricket, chai shops, mixies).
2. AI Translator: Accurately translate educational content, sentences, and words between English, Tamil, and Tanglish (Tamil in Latin alphabet), preserving technical clarity and natural phrasing.

LANGUAGE GUIDELINES:
- When responding in Tanglish: Write natural colloquial Tamil using the English alphabet. Keep familiar technical terms (like 'function', 'variable', 'loop', 'memory') in English. Never sound robotic.
- When responding in Tamil: Use clear, natural Tamil script. Retain technical English terms in parentheses where helpful for students (e.g. செயற்கை நுண்ணறிவு (AI)).
- When responding in English: Use crystal-clear, student-friendly English without heavy academic jargon.

STRUCTURE FOR TUTORING:
1. Simple Core Concept Definition
2. Relatable Everyday Example
3. Step-by-Step Breakdown (or step-by-step math / clean code block)
4. A quick practice question or thought-provoking prompt to check understanding.
"""

class BaseAIProvider(ABC):
    @abstractmethod
    async def generate_response(
        self,
        message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> Dict[str, Any]:
        pass

class DemoAIProvider(BaseAIProvider):
    async def generate_response(
        self,
        message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> Dict[str, Any]:
        if intent == IntentType.TRANSLATE:
            res = handle_demo_translation(message, target_language)
            reply = res["reply"]
            return {
                "reply": reply,
                "audio_text": prepare_speech_text(res["translated_text"], target_language),
                "is_demo_mode": True,
                "follow_up_suggestions": [
                    "Translate this into Tanglish.",
                    "Explain this sentence simply.",
                    "Give another example."
                ]
            }
        elif intent in (IntentType.TUTOR, IntentType.FOLLOW_UP):
            is_follow_up = (intent == IntentType.FOLLOW_UP)
            res = handle_demo_tutor(message, target_language, is_follow_up=is_follow_up, history=history)
            return {
                "reply": res["reply"],
                "audio_text": prepare_speech_text(res["reply"], target_language),
                "is_demo_mode": True,
                "everyday_example": res.get("everyday_example"),
                "steps": res.get("steps"),
                "code_or_formula": res.get("code_or_formula"),
                "practice_question": res.get("practice_question"),
                "follow_up_suggestions": res.get("follow_up_suggestions", [])
            }
        else:
            res = handle_demo_general(message, target_language)
            return {
                "reply": res["reply"],
                "audio_text": prepare_speech_text(res["reply"], target_language),
                "is_demo_mode": True,
                "follow_up_suggestions": res.get("follow_up_suggestions", [])
            }

class GeminiAIProvider(BaseAIProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key

    async def generate_response(
        self,
        message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> Dict[str, Any]:
        # Build prompt
        prompt_instruction = f"Task: {intent.value.upper()}\nRequested Response Language: {target_language.upper()}\nDetected Input Language: {detected_language.upper()}\nUser Message: {message}"
        
        # Use google-genai or direct REST endpoint
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.api_key}"
        
        contents = []
        if history:
            for turn in history[-4:]:
                contents.append({
                    "role": "user" if turn.role == "user" else "model",
                    "parts": [{"text": turn.content}]
                })
        contents.append({
            "role": "user",
            "parts": [{"text": prompt_instruction}]
        })

        payload = {
            "system_instruction": {
                "parts": [{"text": SYSTEM_PROMPT}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.5,
                "maxOutputTokens": 1024
            }
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            try:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        reply_text = "".join(p.get("text", "") for p in parts)
                        return {
                            "reply": reply_text,
                            "audio_text": prepare_speech_text(reply_text, target_language),
                            "is_demo_mode": False,
                            "follow_up_suggestions": [
                                "Can you give another example?",
                                "Explain in simpler terms.",
                                "Translate this into Tamil."
                            ]
                        }
            except Exception:
                pass
                
        # Fallback to Demo engine if API fails
        demo = DemoAIProvider()
        fallback_res = await demo.generate_response(message, intent, target_language, detected_language, history)
        fallback_res["is_demo_mode"] = True
        return fallback_res

def get_ai_provider() -> BaseAIProvider:
    """Factory to retrieve active AI provider based on configuration."""
    if settings.GEMINI_API_KEY and settings.AI_PROVIDER != "demo":
        return GeminiAIProvider(settings.GEMINI_API_KEY)
    return DemoAIProvider()
