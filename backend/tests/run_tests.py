import sys
import os

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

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
from app.services.tutor_translator import assistant_engine

def run_all_tests():
    print("=== Running KuralAI Verification Tests ===")

    # 1. Language Detection Tests
    print("\n[1/7] Testing Language Detection...")
    assert detect_language("Explain machine learning in simple terms") == "en", "Expected English"
    assert detect_language("செயற்கை நுண்ணறிவு என்றால் என்ன?") == "ta", "Expected Tamil"
    assert detect_language("இந்த programming concept எனக்கு புரியல") == "ta", "Expected Tamil"
    assert detect_language("Machine learning na enna?") == "tanglish", "Expected Tanglish"
    assert detect_language("Indha concept ah konjam simple ah sollu") == "tanglish", "Expected Tanglish"
    assert detect_language("Python la function eppadi use panradhu?") == "tanglish", "Expected Tanglish"
    print("PASS: Language detection handles English, Tamil, and Tanglish successfully.")

    # 2. Intent Classification Tests
    print("\n[2/7] Testing Intent Classification...")
    assert classify_intent("Translate 'Knowledge is power' into Tamil") == IntentType.TRANSLATE
    assert classify_intent("Idha Tamil la translate pannu") == IntentType.TRANSLATE
    assert classify_intent("Explain artificial intelligence in simple words.") == IntentType.TUTOR
    assert classify_intent("Python la function na enna?") == IntentType.TUTOR
    history = [ConversationTurn(role="user", content="Explain AI", intent=IntentType.TUTOR)]
    assert classify_intent("Give me another example.", history) == IntentType.FOLLOW_UP
    assert classify_intent("Vanakkam Kural!") == IntentType.GENERAL
    print("PASS: Intent classification correctly separates translation, tutoring, follow-up, and greeting.")

    # 3. Speech Clean Text
    print("\n[3/7] Testing Speech Text Sanitizer...")
    markdown_text = "# Header\nThis is **bold** with `code`.\n```python\nprint(1)\n```\n- Point 1\n- Point 2"
    cleaned = prepare_speech_text(markdown_text, "en")
    assert "#" not in cleaned and "**" not in cleaned and "`" not in cleaned
    assert "Code snippet provided below." in cleaned
    print("PASS: Speech text synthesizer produces clean, speech-friendly strings.")

    # 4. Scenario 1 — English Tutoring
    print("\n[4/7] Testing Scenario 1 (English Tutoring)...")
    tut_en = handle_demo_tutor("Explain artificial intelligence in simple words.", "en")
    assert "Artificial Intelligence" in tut_en["reply"]
    assert len(tut_en["steps"]) > 0
    assert tut_en["everyday_example"] is not None
    print("PASS: Scenario 1 returns structured concept, breakdown, and everyday example.")

    # 5. Scenario 2 — Tamil Tutoring
    print("\n[5/7] Testing Scenario 2 (Tamil Tutoring)...")
    tut_ta = handle_demo_tutor("செயற்கை நுண்ணறிவு என்றால் என்ன?", "ta")
    assert "செயற்கை நுண்ணறிவு" in tut_ta["reply"]
    print("PASS: Scenario 2 returns native Tamil academic explanation.")

    # 6. Scenario 3 — Tanglish Tutoring
    print("\n[6/7] Testing Scenario 3 (Tanglish Tutoring)...")
    tut_tanglish = handle_demo_tutor("Python la function na enna?", "tanglish")
    assert "Function" in tut_tanglish["reply"]
    assert "Mixie" in tut_tanglish["everyday_example"] or "Mixie" in tut_tanglish["reply"]
    print("PASS: Scenario 3 returns natural Tanglish explanation with relatable Indian analogy.")

    # 7. Scenario 4 & 5 — Translation
    print("\n[7/7] Testing Scenario 4 & 5 (Multilingual Translation)...")
    trans_res = handle_demo_translation("Translate 'Knowledge is power' into Tamil.", "ta")
    assert "அறிவே ஆற்றல்" in trans_res["translated_text"]
    
    trans_tanglish = handle_demo_translation("Translate 'Knowledge is power' into Tanglish.", "tanglish")
    assert "Arive" in trans_tanglish["translated_text"] or "power" in trans_tanglish["translated_text"]
    print("PASS: Translation preserves meaning and technical nuance across English, Tamil, and Tanglish.")

    print("\nALL 7 VERIFICATION STAGES PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_all_tests()
