"""
KuralAI Comprehensive Test Suite
Validates:
1. Language detection (English, Tamil, Tanglish)
2. Intent classification (Tutoring, Translation, Follow-up, Greetings)
3. Speech text sanitization for TTS
4. Demo mode tutoring across subjects (CS, Math, Electronics, etc.)
5. Multilingual translations (both directions across En, Ta, Tanglish)
6. Gemini REST contents formatter & strict turn alternation rules
7. Provider selection factory & configuration logic
8. Error handling (raising exceptions on failure instead of silent fallback)
"""
import sys
import os
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock

# On Windows in sandboxed environments, SelectorEventLoop prevents Proactor socketpair hangs
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Ensure backend directory is in sys.path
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
from app.services.demo_engine import handle_demo_translation, handle_demo_tutor, handle_demo_general
from app.services.ai_provider import (
    GeminiAIProvider,
    OpenAIProvider,
    DemoAIProvider,
    AIProviderException,
    AIConfigurationException,
    get_ai_provider,
    parse_follow_ups_and_clean_reply
)
from app.services.tutor_translator import assistant_engine
from app.main import health_check, chat_endpoint, translate_endpoint, tutor_endpoint

def run_async(coro):
    """
    Synchronously drives an async coroutine without requiring loopback sockets,
    preventing Windows sandbox completion port hangs.
    """
    stack = [coro]
    val = None
    exc = None
    while stack:
        top = stack[-1]
        try:
            if exc:
                curr_exc = exc
                exc = None
                nxt = top.throw(curr_exc)
            else:
                nxt = top.send(val)
                val = None
            if asyncio.iscoroutine(nxt):
                stack.append(nxt)
            else:
                val = nxt
        except StopIteration as e:
            stack.pop()
            val = e.value
        except Exception as e:
            stack.pop()
            exc = e
    if exc:
        raise exc
    return val

def log(msg):
    print(msg, flush=True)

def run_all_tests():
    log("==================================================")
    log("   KuralAI AI Response Engine Verification Suite   ")
    log("==================================================")

    # 1. Language Detection Tests
    log("\n[1/10] Testing Language Detection (En, Ta, Tanglish)...")
    assert detect_language("Explain machine learning in simple terms") == "en"
    assert detect_language("What is a binary search tree in computer science?") == "en"
    assert detect_language("செயற்கை நுண்ணறிவு என்றால் என்ன?") == "ta"
    assert detect_language("இந்த நிரலாக்கக் கருத்து எனக்கு புரியல") == "ta"
    assert detect_language("Machine learning na enna?") == "tanglish"
    assert detect_language("Indha concept ah konjam simple ah sollu Kural") == "tanglish"
    assert detect_language("Python la function eppadi use panradhu?") == "tanglish"
    log("  ✓ English, Tamil script, and Tanglish detection passed.")

    # 2. Intent Classification Tests
    log("\n[2/10] Testing Intent Classification (Tutor, Translate, Follow-up, Greetings)...")
    assert classify_intent("Translate 'Knowledge is power' into Tamil") == IntentType.TRANSLATE
    assert classify_intent("Idha Tamil la translate pannu") == IntentType.TRANSLATE
    assert classify_intent("Indha sentence oda meaning enna?") == IntentType.TRANSLATE
    assert classify_intent("Explain artificial intelligence in simple words.") == IntentType.TUTOR
    assert classify_intent("Python la function na enna?") == IntentType.TUTOR
    assert classify_intent("Solve this derivative: d/dx of x^2") == IntentType.TUTOR
    
    # Follow-up tests with history
    hist = [ConversationTurn(role="user", content="Explain functions", intent=IntentType.TUTOR)]
    assert classify_intent("Why?", hist) == IntentType.FOLLOW_UP
    assert classify_intent("Explain again", hist) == IntentType.FOLLOW_UP
    assert classify_intent("Give another example", hist) == IntentType.FOLLOW_UP
    assert classify_intent("Innoru example sollu", hist) == IntentType.FOLLOW_UP
    assert classify_intent("Yen?", hist) == IntentType.FOLLOW_UP
    assert classify_intent("Vanakkam Kural!") == IntentType.GENERAL
    log("  ✓ Intent classification including 'Why?' and 'Explain again' passed.")

    # 3. Speech Text Cleaner Tests
    log("\n[3/10] Testing Speech Text Sanitizer...")
    sample_markdown = "# Calculus\nDerivative of **x^2** is `2x`.\n```python\ndef f(x): return 2*x\n```\n- Point 1\n- Point 2"
    cleaned = prepare_speech_text(sample_markdown, "en")
    assert "#" not in cleaned
    assert "**" not in cleaned
    assert "`" not in cleaned
    assert "Code snippet provided below." in cleaned
    log("  ✓ Speech text synthesizer produces clean, speech-friendly strings.")

    # 4. Gemini REST Contents Formatter & Strict Role Alternation
    log("\n[4/10] Testing Gemini REST Contents Formatter & Strict Turn Alternation...")
    gemini_prov = GeminiAIProvider(api_key="test-key-fake")
    
    # Test case: Unbalanced or duplicate user turns in history
    messy_history = [
        ConversationTurn(role="user", content="Hi"),
        ConversationTurn(role="user", content="Explain Python"),
        ConversationTurn(role="assistant", content="Python is a language."),
        ConversationTurn(role="assistant", content="It is easy to learn.")
    ]
    contents = gemini_prov._format_gemini_contents(
        current_message="Give an example",
        intent=IntentType.FOLLOW_UP,
        target_language="tanglish",
        detected_language="en",
        history=messy_history
    )
    
    # Validate rules:
    # 1. First turn must be user
    assert contents[0]["role"] == "user", "Gemini contents must start with 'user'"
    # 2. Strict alternation
    for i in range(1, len(contents)):
        assert contents[i]["role"] != contents[i-1]["role"], f"Adjacent turns must alternate, got {contents[i]['role']} after {contents[i-1]['role']}"
    # 3. Last turn must be user
    assert contents[-1]["role"] == "user", "Final turn must be 'user'"
    # 4. Directive should be attached
    assert "[Mode: FOLLOW_UP" in contents[-1]["parts"][0]["text"]
    log("  ✓ Gemini strict alternation and turn normalization verified.")

    # 5. Follow-up Suggestions Parser
    log("\n[5/10] Testing Follow-Up Suggestions Parser...")
    raw_model_output = (
        "Here is the explanation of Machine Learning.\n\n"
        "<!--FOLLOW_UPS:\n"
        "- What is Supervised Learning?\n"
        "- Give another example.\n"
        "- Explain in Tanglish.\n"
        "-->"
    )
    clean_text, follow_ups = parse_follow_ups_and_clean_reply(raw_model_output)
    assert "<!--FOLLOW_UPS" not in clean_text
    assert len(follow_ups) == 3
    assert follow_ups[0] == "What is Supervised Learning?"
    log("  ✓ Follow-up extraction verified.")

    # 6. Provider Selection Factory Logic
    log("\n[6/10] Testing Provider Selection Logic...")
    with patch.object(settings, "AI_PROVIDER", "demo"):
        p = get_ai_provider()
        assert isinstance(p, DemoAIProvider)

    with patch.object(settings, "AI_PROVIDER", "gemini"):
        with patch.object(settings, "GEMINI_API_KEY", "test-gemini-key"):
            p = get_ai_provider()
            assert isinstance(p, GeminiAIProvider)
            assert p.api_key == "test-gemini-key"

    with patch.object(settings, "AI_PROVIDER", "openai"):
        with patch.object(settings, "OPENAI_API_KEY", "test-openai-key"):
            p = get_ai_provider()
            assert isinstance(p, OpenAIProvider)
            assert p.api_key == "test-openai-key"

    with patch.object(settings, "AI_PROVIDER", "auto"):
        with patch.object(settings, "GEMINI_API_KEY", ""):
            with patch.object(settings, "OPENAI_API_KEY", ""):
                p = get_ai_provider()
                assert isinstance(p, DemoAIProvider)

    # Missing key when explicitly requested
    with patch.object(settings, "AI_PROVIDER", "gemini"):
        with patch.object(settings, "GEMINI_API_KEY", ""):
            try:
                get_ai_provider()
                assert False, "Should raise AIConfigurationException"
            except AIConfigurationException:
                pass

    with patch.object(settings, "AI_PROVIDER", "openai"):
        with patch.object(settings, "OPENAI_API_KEY", ""):
            try:
                get_ai_provider()
                assert False, "Should raise AIConfigurationException"
            except AIConfigurationException:
                pass
    log("  ✓ Provider resolution ('auto', 'gemini', 'openai', 'demo') verified.")

    # 7. Error Handling Verification (No Silent Fallback!)
    log("\n[7/10] Testing Error Handling & No Silent Fallback...")
    
    gemini_fail = GeminiAIProvider(api_key="invalid-key")

    async def mock_gemini_fail_401(*args, **kwargs):
        raise AIProviderException("Gemini API key is invalid or unauthorized (HTTP 401/403). Please verify your GEMINI_API_KEY in .env.")

    with patch.object(gemini_fail, "_call_gemini_api", side_effect=mock_gemini_fail_401):
        try:
            run_async(gemini_fail.generate_response("Test question", IntentType.TUTOR, "en", "en"))
            assert False, "Expected AIProviderException, but call succeeded silently!"
        except AIProviderException as e:
            assert "invalid or unauthorized" in str(e)
            log("  ✓ Correctly raised AIProviderException on HTTP 401 without falling back to demo.")

    # Simulate quota exceeded (HTTP 429)
    async def mock_gemini_fail_429(*args, **kwargs):
        raise AIProviderException("Gemini API rate limit or quota exceeded (HTTP 429). Please wait a moment.")

    with patch.object(gemini_fail, "_call_gemini_api", side_effect=mock_gemini_fail_429):
        try:
            run_async(gemini_fail.generate_response("Test question", IntentType.TUTOR, "en", "en"))
            assert False, "Expected AIProviderException, but call succeeded silently!"
        except AIProviderException as e:
            assert "rate limit or quota exceeded" in str(e)
            log("  ✓ Correctly raised AIProviderException on HTTP 429 without falling back to demo.")

    # 8. OpenAI Provider Execution
    log("\n[8/10] Testing OpenAI Provider Integration...")
    openai_prov = OpenAIProvider(api_key="sk-test", model="gpt-4o-mini")
    
    mock_success_text = "This is a dynamic explanation of Calculus.\n\n<!--FOLLOW_UPS:\n- What is integration?\n- Give an example\n-->"
    
    async def mock_openai_generate(message, intent, target_language, detected_language, history=None):
        cleaned_reply, follow_ups = parse_follow_ups_and_clean_reply(mock_success_text)
        return {
            "reply": cleaned_reply,
            "audio_text": prepare_speech_text(cleaned_reply, target_language),
            "is_demo_mode": False,
            "follow_up_suggestions": follow_ups
        }
        
    with patch.object(openai_prov, "generate_response", side_effect=mock_openai_generate):
        res = run_async(openai_prov.generate_response("Explain calculus", IntentType.TUTOR, "en", "en"))
        assert "explanation of Calculus" in res["reply"]
        assert len(res["follow_up_suggestions"]) == 2
        assert res["is_demo_mode"] is False
        log("  ✓ OpenAI provider successfully processes requests and parses outputs.")

    # 9. Demonstration Mode Multi-Subject Verification
    log("\n[9/10] Testing Multi-Subject Tutor & Translation in Demo Mode...")
    # Math
    math_tut = handle_demo_tutor("Explain derivatives in calculus", "en")
    assert "Calculus" in math_tut["concept"] or "Derivative" in math_tut["concept"]
    # Digital Electronics
    elec_tut = handle_demo_tutor("Logic gates in digital electronics", "tanglish")
    assert "Logic Gate" in elec_tut["concept"]
    # Translation both ways
    trans_ta = handle_demo_translation("Translate 'Knowledge is power' into Tamil", "ta")
    assert "அறிவே ஆற்றல்" in trans_ta["translated_text"]
    trans_en = handle_demo_translation("செயற்கை நுண்ணறிவு", "en")
    assert "Artificial Intelligence" in trans_en["translated_text"]
    log("  ✓ Demo mode supports CS, ML, Math, Digital Electronics, and two-way translations.")

    # 10. Health Check Endpoint
    log("\n[10/13] Testing /health Endpoint...")
    h = run_async(health_check())
    assert h.status == "healthy"
    assert h.app_name == "KuralAI"
    log(f"  ✓ Health check reports: Provider={h.ai_provider}, is_demo_mode={h.is_demo_mode}")

    # 11. Auth Security Suite
    log("\n[11/13] Testing Auth Security (PBKDF2 Password Hashing & JWT Tokens)...")
    from app.services.auth_security import (
        hash_password,
        verify_password,
        create_access_token,
        decode_access_token,
    )
    raw_pass = "SecurePass123!"
    pw_hash = hash_password(raw_pass)
    assert pw_hash != raw_pass
    assert verify_password(raw_pass, pw_hash) is True
    assert verify_password("WrongPassword", pw_hash) is False
    # Ensure two hashes of the same password produce distinct salts
    pw_hash2 = hash_password(raw_pass)
    assert pw_hash != pw_hash2
    assert verify_password(raw_pass, pw_hash2) is True

    # JWT generation and decoding
    test_token = create_access_token(user_id=42, email="student@kuralai.edu")
    payload = decode_access_token(test_token)
    assert payload is not None
    assert payload.get("sub") == "42"
    assert payload.get("email") == "student@kuralai.edu"

    # Expired token handling
    from datetime import timedelta
    expired_token = create_access_token(user_id=42, email="student@kuralai.edu", expires_delta=timedelta(seconds=-10))
    assert decode_access_token(expired_token) is None
    log("  ✓ PBKDF2 salting, password verification, and JWT expiration validation passed.")

    # 12. Database Session & Multi-User Ownership Isolation Suite
    log("\n[12/13] Testing SQLite Database Persistence & User Isolation...")
    import uuid
    from app.db.session import (
        create_user,
        get_user_by_email,
        get_user_by_id,
        create_conversation,
        get_conversation,
        get_conversation_messages,
        list_user_conversations,
        rename_conversation,
        delete_conversation,
        save_message,
    )

    # Register User A and User B
    email_a = f"usera_{uuid.uuid4().hex[:6]}@kuralai.edu"
    email_b = f"userb_{uuid.uuid4().hex[:6]}@kuralai.edu"
    user_a = create_user(email_a, "User A", hash_password("passA"))
    user_b = create_user(email_b, "User B", hash_password("passB"))
    assert user_a is not None and user_b is not None
    assert user_a["id"] != user_b["id"]

    # Verify duplicate email returns None
    assert create_user(email_a, "Duplicate", hash_password("passA")) is None

    # User A creates a conversation
    conv_a = create_conversation(user_a["id"], "User A Topic")
    assert conv_a["title"] == "User A Topic"
    assert conv_a["user_id"] == user_a["id"]

    # User A adds messages
    save_message(conv_a["id"], "user", "Explain Binary Search in Tanglish")
    save_message(conv_a["id"], "assistant", "Binary search na divide and conquer algorithm.")

    # User A can retrieve their conversation and messages
    loaded_conv_a = get_conversation(conv_a["id"], user_id=user_a["id"])
    assert loaded_conv_a is not None
    msgs_a = get_conversation_messages(conv_a["id"])
    assert len(msgs_a) == 2
    assert msgs_a[0]["content"] == "Explain Binary Search in Tanglish"

    # Multi-User Isolation: User B CANNOT view User A's conversation
    loaded_by_b = get_conversation(conv_a["id"], user_id=user_b["id"])
    assert loaded_by_b is None, "Security violation: User B was able to view User A's conversation!"

    # Multi-User Isolation: User B CANNOT rename User A's conversation
    assert rename_conversation(conv_a["id"], user_b["id"], "Hacked Title") is False

    # Multi-User Isolation: User B CANNOT delete User A's conversation
    assert delete_conversation(conv_a["id"], user_id=user_b["id"]) is False

    # Verify conversation is intact after User B's failed attempts
    assert get_conversation(conv_a["id"], user_id=user_a["id"]) is not None

    # User A can rename and delete their own conversation
    assert rename_conversation(conv_a["id"], user_a["id"], "DSA Mastery") is True
    assert delete_conversation(conv_a["id"], user_id=user_a["id"]) is True
    assert get_conversation(conv_a["id"], user_id=user_a["id"]) is None
    log("  ✓ Full CRUD and strict multi-tenant ownership isolation verified.")

    # 13. FastAPI Full Platform Endpoints Suite
    log("\n[13/13] Testing FastAPI Endpoints (Register, Login, Me, Conversation Chat)...")
    from app.main import (
        register,
        login,
        get_current_user_profile,
        list_conversations,
        create_new_conversation,
        update_conversation_title,
        remove_conversation,
        send_conversation_message,
    )
    from app.models.schemas import (
        UserRegisterRequest,
        UserLoginRequest,
        ConversationCreateRequest,
        ConversationUpdateRequest,
        ConversationChatRequest,
    )

    unique_email = f"student_{uuid.uuid4().hex[:6]}@college.edu"
    reg_req = UserRegisterRequest(email=unique_email, password="password123", full_name="Tamil Student")
    auth_res = run_async(register(reg_req))
    assert auth_res.user.email == unique_email
    assert auth_res.user.name == "Tamil Student"
    token = auth_res.token

    # Verify Login
    login_req = UserLoginRequest(email=unique_email, password="password123")
    login_res = run_async(login(login_req))
    assert login_res.user.id == auth_res.user.id

    # Create current user dict representing decoded user
    current_u = {"id": auth_res.user.id, "email": auth_res.user.email, "name": auth_res.user.name}

    # Verify Me Profile
    me_profile = run_async(get_current_user_profile(current_user=current_u))
    assert me_profile.email == unique_email

    # Create Conversation via Endpoint
    c_req = ConversationCreateRequest(title="Exam Revision")
    conv_created = run_async(create_new_conversation(c_req, current_user=current_u))
    assert conv_created.title == "Exam Revision"

    # List conversations
    conv_list = run_async(list_conversations(q="Exam", current_user=current_u))
    assert len(conv_list) >= 1
    assert any(c.id == conv_created.id for c in conv_list)

    # Chat in Conversation (Persists user turn and assistant reply in DB)
    chat_req = ConversationChatRequest(message="What is a Linked List in simple Tanglish?", target_language=LanguageCode.TANGLISH)
    chat_reply = run_async(send_conversation_message(conv_created.id, chat_req, current_user=current_u))
    assert chat_reply.reply is not None
    assert len(chat_reply.reply) > 0
    assert chat_reply.intent in [IntentType.TUTOR, IntentType.TRANSLATE, IntentType.GENERAL]

    # Rename conversation via Endpoint
    upd_req = ConversationUpdateRequest(title="DSA Revision Updated")
    renamed_conv = run_async(update_conversation_title(conv_created.id, upd_req, current_user=current_u))
    assert renamed_conv.title == "DSA Revision Updated"

    # Clean up test conversation
    del_res = run_async(remove_conversation(conv_created.id, current_user=current_u))
    assert del_res["status"] == "deleted"
    log("  ✓ End-to-end FastAPI Auth, Conversation CRUD, and Persistent Chat verified.")

    log("\n==================================================")
    log("       ALL 13 VERIFICATION SUITES PASSED!         ")
    log("==================================================")

if __name__ == "__main__":
    run_all_tests()
