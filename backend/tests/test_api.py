import sys
import os
from unittest.mock import patch, MagicMock

# Ensure backend directory is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
from app.services.language import detect_language, resolve_target_language, prepare_speech_text
from app.services.intent import classify_intent
from app.models.schemas import (
    IntentType,
    ConversationTurn,
    ChatRequest,
    LanguageCode,
    TranslationRequest,
    TutorRequest
)
from app.services.demo_engine import (
    handle_demo_tutor,
    handle_demo_translation,
    handle_demo_general,
    TUTOR_KNOWLEDGE_BASE
)
from app.services.ai_provider import (
    GeminiAIProvider,
    OpenAIProvider,
    DemoAIProvider,
    AIProviderException,
    AIConfigurationException,
    get_ai_provider,
    parse_follow_ups_and_clean_reply
)

def test_language_detection():
    assert detect_language("Explain machine learning in simple terms") == "en"
    assert detect_language("செயற்கை நுண்ணறிவு என்றால் என்ன?") == "ta"
    assert detect_language("இந்த programming concept எனக்கு புரியல") == "ta"
    assert detect_language("Machine learning na enna?") == "tanglish"
    assert detect_language("Indha concept ah konjam simple ah sollu") == "tanglish"
    assert detect_language("Python la function eppadi use panradhu?") == "tanglish"

def test_intent_classification():
    assert classify_intent("Translate 'Knowledge is power' into Tamil") == IntentType.TRANSLATE
    assert classify_intent("Idha Tamil la translate pannu") == IntentType.TRANSLATE
    assert classify_intent("Explain artificial intelligence in simple words.") == IntentType.TUTOR
    assert classify_intent("Python la function na enna?") == IntentType.TUTOR
    
    # Follow-up tests with history
    history = [ConversationTurn(role="user", content="Explain AI", intent=IntentType.TUTOR)]
    assert classify_intent("Why?", history) == IntentType.FOLLOW_UP
    assert classify_intent("Explain again", history) == IntentType.FOLLOW_UP
    assert classify_intent("Give me another example.", history) == IntentType.FOLLOW_UP
    assert classify_intent("Vanakkam Kural!") == IntentType.GENERAL

def test_speech_cleaner():
    text = "# Title\nThis is **bold** with `code`.\n```python\nprint(1)\n```\n- Point"
    cleaned = prepare_speech_text(text, "en")
    assert "#" not in cleaned and "**" not in cleaned and "`" not in cleaned
    assert "Code snippet provided below." in cleaned

def test_gemini_format_contents():
    p = GeminiAIProvider(api_key="test-key")
    history = [
        ConversationTurn(role="user", content="Hi"),
        ConversationTurn(role="user", content="What is AI?"),
        ConversationTurn(role="assistant", content="AI is artificial intelligence."),
    ]
    contents = p._format_gemini_contents("Explain again", IntentType.FOLLOW_UP, "en", "en", history)
    assert contents[0]["role"] == "user"
    assert contents[-1]["role"] == "user"
    for i in range(1, len(contents)):
        assert contents[i]["role"] != contents[i-1]["role"]

def test_follow_up_parser():
    raw = "Concept overview.\n\n<!--FOLLOW_UPS:\n- Question 1\n- Question 2\n-->"
    clean, follow_ups = parse_follow_ups_and_clean_reply(raw)
    assert clean == "Concept overview."
    assert len(follow_ups) == 2
    assert follow_ups[0] == "Question 1"

def test_provider_selection_factory():
    with patch.object(settings, "AI_PROVIDER", "demo"):
        assert isinstance(get_ai_provider(), DemoAIProvider)

    with patch.object(settings, "AI_PROVIDER", "gemini"):
        with patch.object(settings, "GEMINI_API_KEY", "gemini-secret"):
            p = get_ai_provider()
            assert isinstance(p, GeminiAIProvider)
            assert p.api_key == "gemini-secret"

    with patch.object(settings, "AI_PROVIDER", "openai"):
        with patch.object(settings, "OPENAI_API_KEY", "openai-secret"):
            p = get_ai_provider()
            assert isinstance(p, OpenAIProvider)
            assert p.api_key == "openai-secret"

def test_scenario_1_english_tutoring():
    res = handle_demo_tutor("Explain artificial intelligence in simple words.", "en")
    assert res["concept"] == "Artificial Intelligence (AI)"
    assert "Google Maps" in res["everyday_example"]
    assert len(res["steps"]) > 0

def test_scenario_2_tamil_tutoring():
    res = handle_demo_tutor("செயற்கை நுண்ணறிவு என்றால் என்ன?", "ta")
    assert res["concept"] == "Artificial Intelligence (AI)"
    assert "செயற்கை நுண்ணறிவு" in res["reply"]

def test_scenario_3_tanglish_tutoring():
    res = handle_demo_tutor("Python la function na enna?", "tanglish")
    assert "Function" in res["concept"]
    assert "Mixie" in res["everyday_example"]
    assert "def " in res["code_or_formula"]

def test_scenario_4_translation():
    res = handle_demo_translation("Translate 'Knowledge is power' into Tamil.", "ta")
    assert "அறிவே ஆற்றல்" in res["translated_text"]

def test_scenario_6_follow_up():
    res = handle_demo_tutor(
        "Give me another example.",
        "en",
        is_follow_up=True,
        history=[ConversationTurn(role="user", content="Explain machine learning", intent=IntentType.TUTOR)]
    )
    assert "Additional Perspective" in res["reply"] or "Machine Learning" in res["concept"]

def test_auth_hashing_and_jwt():
    from app.services.auth_security import hash_password, verify_password, create_access_token, decode_access_token
    h = hash_password("Secret123")
    assert verify_password("Secret123", h) is True
    assert verify_password("Wrong", h) is False

    t = create_access_token(user_id=1, email="test@kuralai.edu", name="Student")
    payload = decode_access_token(t)
    assert payload is not None
    assert payload["email"] == "test@kuralai.edu"

def test_db_isolation_and_ownership():
    import uuid
    from app.db.session import (
        create_user,
        create_conversation,
        get_conversation,
        save_message,
        get_conversation_messages,
        rename_conversation,
        delete_conversation,
    )
    from app.services.auth_security import hash_password

    u1_email = f"u1_{uuid.uuid4().hex[:6]}@edu.in"
    u2_email = f"u2_{uuid.uuid4().hex[:6]}@edu.in"
    u1 = create_user(u1_email, "User One", hash_password("pass"))
    u2 = create_user(u2_email, "User Two", hash_password("pass"))

    conv = create_conversation(u1["id"], "Calculus Notes")
    save_message(conv["id"], "user", "Integration formulas")
    
    # User 1 can access
    assert get_conversation(conv["id"], user_id=u1["id"]) is not None
    assert len(get_conversation_messages(conv["id"])) == 1

    # User 2 CANNOT access or rename or delete User 1's conversation
    assert get_conversation(conv["id"], user_id=u2["id"]) is None
    assert rename_conversation(conv["id"], user_id=u2["id"], new_title="Stolen") is False
    assert delete_conversation(conv["id"], user_id=u2["id"]) is False

    # Cleanup by User 1
    assert delete_conversation(conv["id"], user_id=u1["id"]) is True

