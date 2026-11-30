"""
AI Provider Interface and Implementations for KuralAI.
Supports Google Gemini REST API, OpenAI-compatible APIs, and local Demonstration Engine.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import re
import httpx
from ..config import settings
from ..models.schemas import IntentType, ConversationTurn
from .demo_engine import handle_demo_translation, handle_demo_tutor, handle_demo_general
from .language import prepare_speech_text

SYSTEM_PROMPT = """You are Kural, a friendly, intelligent, and patient AI learning companion designed especially for Indian college and university students.

You have two primary capabilities combined into one seamless assistant:
1. AI Tutor: Explain academic concepts across Computer Science, Mathematics, Machine Learning, Artificial Intelligence, Data Structures & Algorithms, Digital Electronics, and general academic subjects. Break down difficult topics into simple steps, using relatable everyday Indian analogies (like Google Maps, cricket, chai stalls, kitchen mixies, UPI payments). Provide clean code snippets or formulas when helpful.
2. AI Translator: Accurately translate conversations, sentences, words, and educational content between English, Tamil, and Tanglish (Tamil in Latin script). Preserve original context, tone, and technical terminology.

LANGUAGE BEHAVIOR:
- ENGLISH: Respond in clear, student-friendly, jargon-free English.
- TAMIL (தமிழ்): Respond in natural, grammatically correct Tamil script. Retain familiar English technical terms in parentheses (e.g., செயற்கை நுண்ணறிவு (AI), மாறிகள் (Variables)).
- TANGLISH: Respond in natural spoken Tamil written with the English alphabet. Keep familiar technical English keywords (e.g. 'function', 'loop', 'memory', 'array', 'pointer', 'gradient descent') in English so students can easily follow.

FORMATTING GUIDELINES FOR TUTORING:
- Direct, clear definition of the concept.
- Everyday relatable real-world example.
- Step-by-step logic breakdown.
- Code block (with language identifier) or formula when applicable.
- A quick self-check question to test the student's understanding.

FOLLOW-UP AND CONVERSATION:
- When a student asks follow-up questions ("Why?", "Explain again", "Give another example", "What about arrays?", "Indha concept innum simple ah sollu"), maintain context of the previous conversation. Do not start over or lose track of what was discussed.

SUGGESTED FOLLOW-UPS:
At the very end of your response, optionally include 2-3 short suggested next questions in this format:
<!--FOLLOW_UPS:
- Suggestion 1
- Suggestion 2
- Suggestion 3
-->
"""

class AIProviderException(Exception):
    """Base exception for external AI provider errors."""
    pass

class AIConfigurationException(AIProviderException):
    """Raised when an AI provider is requested without required configuration."""
    pass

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

def parse_follow_ups_and_clean_reply(raw_text: str) -> tuple[str, List[str]]:
    """Extracts follow-up suggestions from model text and returns clean reply."""
    follow_ups: List[str] = []
    
    # Check for <!--FOLLOW_UPS: ... -->
    match = re.search(r'<!--\s*FOLLOW_UPS:\s*([\s\S]*?)-->', raw_text)
    if match:
        block = match.group(1)
        for line in block.strip().split('\n'):
            cleaned_line = line.strip().lstrip('-*•0123456789. ')
            if cleaned_line:
                follow_ups.append(cleaned_line)
        cleaned_text = raw_text[:match.start()].strip()
    else:
        cleaned_text = raw_text.strip()
        
    return cleaned_text, follow_ups[:3]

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
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", fallback_model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model = model
        self.fallback_model = fallback_model

    def _format_gemini_contents(
        self,
        current_message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> List[Dict[str, Any]]:
        """
        Formats and normalizes conversation history for the Gemini REST API.
        Enforces Gemini rules:
        - Roles must be 'user' or 'model'.
        - Must strictly alternate 'user' -> 'model' -> 'user' -> 'model'.
        - First turn must be 'user'.
        - The current user prompt is the final turn.
        """
        raw_turns: List[Dict[str, str]] = []

        if history:
            for turn in history:
                content = turn.content.strip()
                if not content:
                    continue
                role = "user" if turn.role == "user" else "model"
                raw_turns.append({"role": role, "text": content})

        # Collapse consecutive turns of the same role
        collapsed: List[Dict[str, str]] = []
        for t in raw_turns:
            if not collapsed:
                collapsed.append(t)
            elif collapsed[-1]["role"] == t["role"]:
                # Merge consecutive turns of same role
                collapsed[-1]["text"] += "\n\n" + t["text"]
            else:
                collapsed.append(t)

        # Gemini requires that the first turn be 'user'
        while collapsed and collapsed[0]["role"] != "user":
            collapsed.pop(0)

        # Build prompt directive for current turn
        instruction_prefix = f"[Mode: {intent.value.upper()} | Target Language: {target_language.upper()} | Detected Input: {detected_language.upper()}]\n"
        final_user_text = f"{instruction_prefix}{current_message}"

        # If the last turn in collapsed is 'user', merge with current turn
        # otherwise append as new 'user' turn
        if collapsed and collapsed[-1]["role"] == "user":
            collapsed[-1]["text"] += f"\n\n{final_user_text}"
        else:
            collapsed.append({"role": "user", "text": final_user_text})

        # Keep at most last 10 alternating turns to maintain context without overloading
        if len(collapsed) > 11:
            collapsed = collapsed[-11:]
            # Ensure it starts with 'user'
            if collapsed[0]["role"] != "user":
                collapsed.pop(0)

        # Convert to Gemini contents format
        return [{"role": t["role"], "parts": [{"text": t["text"]}]} for t in collapsed]

    async def _call_gemini_api(self, model_name: str, payload: Dict[str, Any]) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.post(url, json=payload, headers=headers)
            except httpx.TimeoutException:
                raise AIProviderException("Gemini API request timed out (30s limit exceeded). Please try again.")
            except httpx.ConnectError:
                raise AIProviderException("Failed to connect to Google Gemini API. Please check your internet connection.")
            except Exception as e:
                raise AIProviderException(f"Network error while communicating with Gemini API: {str(e)}")

        if resp.status_code == 200:
            data = resp.json()
            candidates = data.get("candidates", [])
            if not candidates:
                raise AIProviderException("Gemini returned no response candidates.")
            content = candidates[0].get("content", {})
            parts = content.get("parts", [])
            if not parts:
                finish_reason = candidates[0].get("finishReason", "UNKNOWN")
                raise AIProviderException(f"Gemini did not generate content (Reason: {finish_reason}).")
            return "".join(p.get("text", "") for p in parts)

        # Handle HTTP errors with meaningful messages
        status_code = resp.status_code
        try:
            error_json = resp.json()
            error_message = error_json.get("error", {}).get("message", resp.text)
        except Exception:
            error_message = resp.text[:200]

        if status_code in (401, 403):
            raise AIProviderException(
                "Gemini API key is invalid or unauthorized (HTTP 401/403). Please verify your GEMINI_API_KEY in .env."
            )
        elif status_code == 429:
            raise AIProviderException(
                "Gemini API rate limit or quota exceeded (HTTP 429). Please wait a moment or check your Google AI account quota."
            )
        elif status_code == 404:
            raise AIProviderException(f"Gemini model '{model_name}' was not found (HTTP 404).")
        elif status_code == 400:
            raise AIProviderException(f"Gemini API Bad Request (HTTP 400): {error_message}")
        else:
            raise AIProviderException(f"Gemini API error (HTTP {status_code}): {error_message}")

    async def generate_response(
        self,
        message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> Dict[str, Any]:
        contents = self._format_gemini_contents(
            current_message=message,
            intent=intent,
            target_language=target_language,
            detected_language=detected_language,
            history=history
        )

        payload = {
            "systemInstruction": {
                "parts": [{"text": SYSTEM_PROMPT}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.6,
                "maxOutputTokens": 2048,
                "topP": 0.95
            }
        }

        # Try primary model, fallback to secondary if 404
        try:
            raw_reply = await self._call_gemini_api(self.model, payload)
        except AIProviderException as e:
            if "404" in str(e) and self.model != self.fallback_model:
                # Try fallback model
                raw_reply = await self._call_gemini_api(self.fallback_model, payload)
            else:
                raise e

        cleaned_reply, follow_ups = parse_follow_ups_and_clean_reply(raw_reply)

        if not follow_ups:
            if target_language == "ta":
                follow_ups = ["இன்னொரு உதாரணம் கொடுங்கள்", "இதை Tanglish இல் விளக்குங்கள்", "சுய மதிப்பீட்டுக் கேள்வி கேட்கவும்"]
            elif target_language == "tanglish":
                follow_ups = ["Innoru simple example sollu", "Tamil script la explain pannu", "Idhoda practice question enna?"]
            else:
                follow_ups = ["Can you give another real-world example?", "Explain in simpler terms.", "Explain this in Tanglish."]

        return {
            "reply": cleaned_reply,
            "audio_text": prepare_speech_text(cleaned_reply, target_language),
            "is_demo_mode": False,
            "follow_up_suggestions": follow_ups
        }

class OpenAIProvider(BaseAIProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    async def generate_response(
        self,
        message: str,
        intent: IntentType,
        target_language: str,
        detected_language: str,
        history: Optional[List[ConversationTurn]] = None
    ) -> Dict[str, Any]:
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        if history:
            for turn in history[-8:]:
                content = turn.content.strip()
                if content:
                    role = "user" if turn.role == "user" else "assistant"
                    messages.append({"role": role, "content": content})

        instruction_prefix = f"[Mode: {intent.value.upper()} | Target Language: {target_language.upper()} | Detected Input: {detected_language.upper()}]\n"
        messages.append({"role": "user", "content": f"{instruction_prefix}{message}"})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.6,
            "max_tokens": 2048
        }

        url = f"{self.base_url}/chat/completions"

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                resp = await client.post(url, json=payload, headers=headers)
            except httpx.TimeoutException:
                raise AIProviderException("OpenAI API request timed out (30s limit exceeded). Please try again.")
            except httpx.ConnectError:
                raise AIProviderException("Failed to connect to OpenAI API. Please check your network connection.")
            except Exception as e:
                raise AIProviderException(f"Network error while communicating with OpenAI API: {str(e)}")

        if resp.status_code == 200:
            data = resp.json()
            choices = data.get("choices", [])
            if not choices:
                raise AIProviderException("OpenAI returned no choices.")
            raw_reply = choices[0].get("message", {}).get("content", "")
            cleaned_reply, follow_ups = parse_follow_ups_and_clean_reply(raw_reply)

            if not follow_ups:
                if target_language == "ta":
                    follow_ups = ["இன்னொரு உதாரணம் கொடுங்கள்", "இதை Tanglish இல் விளக்குங்கள்", "அடுத்த படியை விளக்குங்கள்"]
                elif target_language == "tanglish":
                    follow_ups = ["Innoru example sollu Kural", "English la explain pannu", "Idhoda practice question enna?"]
                else:
                    follow_ups = ["Can you give another example?", "Explain in simpler terms.", "Explain this in Tanglish."]

            return {
                "reply": cleaned_reply,
                "audio_text": prepare_speech_text(cleaned_reply, target_language),
                "is_demo_mode": False,
                "follow_up_suggestions": follow_ups
            }

        # Handle errors
        status_code = resp.status_code
        try:
            error_json = resp.json()
            error_message = error_json.get("error", {}).get("message", resp.text)
        except Exception:
            error_message = resp.text[:200]

        if status_code in (401, 403):
            raise AIProviderException("OpenAI API key is invalid or unauthorized (HTTP 401/403). Please verify your OPENAI_API_KEY in .env.")
        elif status_code == 429:
            raise AIProviderException("OpenAI rate limit or quota exceeded (HTTP 429). Please check your account quota and billing.")
        elif status_code == 404:
            raise AIProviderException(f"OpenAI model '{self.model}' not found (HTTP 404).")
        else:
            raise AIProviderException(f"OpenAI API error (HTTP {status_code}): {error_message}")

def get_ai_provider() -> BaseAIProvider:
    """Factory to retrieve active AI provider based on configuration."""
    provider_name = settings.resolved_provider
    
    if provider_name == "gemini":
        if not settings.GEMINI_API_KEY.strip():
            raise AIConfigurationException(
                "AI_PROVIDER is configured for 'gemini', but GEMINI_API_KEY is not set in .env."
            )
        return GeminiAIProvider(
            api_key=settings.GEMINI_API_KEY,
            model=settings.GEMINI_MODEL,
            fallback_model=settings.GEMINI_FALLBACK_MODEL
        )
    elif provider_name == "openai":
        if not settings.OPENAI_API_KEY.strip():
            raise AIConfigurationException(
                "AI_PROVIDER is configured for 'openai', but OPENAI_API_KEY is not set in .env."
            )
        return OpenAIProvider(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
            base_url=settings.OPENAI_BASE_URL
        )
    else:
        return DemoAIProvider()
