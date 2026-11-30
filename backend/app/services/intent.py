import re
from typing import List, Optional
from ..models.schemas import IntentType, ConversationTurn

TRANSLATE_PATTERNS = [
    r'\btranslate\b', r'\btranslation\b', r'\bmeaning\b', r'\bwhat does .* mean\b',
    r'\btamil la enna\b', r'\benglish la enna\b', r'\btanglish la enna\b',
    r'\btamil la translate\b', r'\benglish la translate\b', r'\btanglish la translate\b',
    r'\bidha .* la translate\b', r'\bindha .* translate\b', r'\binto tamil\b',
    r'\binto english\b', r'\binto tanglish\b', r'\bமொழிபெயர்க்கவும்\b', r'\bபொருள் என்ன\b',
    r'\bதமிழ்ல சொல்லு\b', r'\bஇதை ஆங்கிலத்தில்\b', r'\btamil artham\b', r'\bmeaning enna\b'
]
TRANSLATE_REGEX = re.compile('|'.join(TRANSLATE_PATTERNS), re.IGNORECASE)

FOLLOW_UP_PATTERNS = [
    r'^\s*why\??\s*$', r'\bwhy so\b', r'^\s*yen\??\s*$', r'^\s*ethukku\??\s*$',
    r'\banother example\b', r'\bgive another example\b', r'\bone more example\b',
    r'\bmore examples?\b', r'\bexplain that again\b', r'\bexplain again\b',
    r'\bcan you explain again\b', r'\bonce more\b', r'\btell me more\b',
    r'\bin simpler (?:words|terms|language)\b', r'\bsimpler please\b',
    r'\binoru example\b', r'\binnoru example\b', r'\bmarubadiyum sollu\b',
    r'\bmarupadiyum sollu\b', r'\bpuriyala innum\b', r'\bkonjam simple ah\b',
    r'\bsimple ah sollu\b', r'\bwhat about\b', r'\bcontinue\b', r'\bnext step\b',
    r'\badhukku apparam\b', r'\badhula innum\b', r'\bமறுபடியும் விளக்கு\b',
    r'\bஇன்னொரு உதாரணம்\b', r'\bஏன்\??\s*$', r'\bஅடுத்த படி\b'
]
FOLLOW_UP_REGEX = re.compile('|'.join(FOLLOW_UP_PATTERNS), re.IGNORECASE)

TUTOR_KEYWORDS = [
    r'\bexplain\b', r'\bwhat is\b', r'\bhow to\b', r'\bhow does\b', r'\bwhy is\b',
    r'\bteach\b', r'\bdifference between\b', r'\bconcept\b', r'\bna enna\b',
    r'\beppadi work\b', r'\beppadi pannu\b', r'\bpuriyala\b', r'\bcode\b',
    r'\bfunction\b', r'\balgorithm\b', r'\bpython\b', r'\bjavascript\b',
    r'\bmachine learning\b', r'\bartificial intelligence\b', r'\bdata structure\b',
    r'\bloop\b', r'\barray\b', r'\bmath\b', r'\bderivative\b', r'\bmatrix\b',
    r'\bcalculus\b', r'\bprobability\b', r'\belectronics\b', r'\blogic gate\b',
    r'\bவிளக்குக\b', r'\bஎன்றால் என்ன\b', r'\bஎப்படி செயல்படுகிறது\b',
    r'\bகணக்கு\b', r'\bசூத்திரம்\b'
]
TUTOR_REGEX = re.compile('|'.join(TUTOR_KEYWORDS), re.IGNORECASE)

GREETING_PATTERNS = [
    r'^\s*hi\b', r'^\s*hello\b', r'^\s*hey\b', r'^\s*vanakkam\b', r'^\s*வணக்கம்\b',
    r'^\s*who are you\b', r'^\s*neenga yaaru\b', r'^\s*how are you\b', r'^\s*epdi irukinga\b'
]
GREETING_REGEX = re.compile('|'.join(GREETING_PATTERNS), re.IGNORECASE)

def classify_intent(message: str, history: Optional[List[ConversationTurn]] = None) -> IntentType:
    """
    Infers intent from the user message and optional conversation history.
    """
    clean = message.strip()
    
    # 1. Direct translation cues take precedence if translation keywords are present
    if TRANSLATE_REGEX.search(clean):
        return IntentType.TRANSLATE
        
    # 2. Contextual follow-up cues
    if FOLLOW_UP_REGEX.search(clean):
        return IntentType.FOLLOW_UP
        
    # 3. If there is conversation history and the message is very short (e.g. "why?", "and then?", "arrays?")
    if history and len(history) > 0 and len(clean.split()) <= 4:
        # Check if last turns were academic/tutor
        last_turn = history[-1]
        if last_turn.intent in (IntentType.TUTOR, IntentType.FOLLOW_UP):
            return IntentType.FOLLOW_UP

    # 4. Explicit tutoring/academic inquiry
    if TUTOR_REGEX.search(clean):
        return IntentType.TUTOR
        
    # 5. Greeting or personal question to Kural
    if GREETING_REGEX.search(clean):
        return IntentType.GENERAL

    # 6. Informational query defaults to TUTOR, else GENERAL
    if any(q in clean.lower() for q in ['what', 'why', 'how', 'can', 'explain', 'enna', 'epdi', 'solve', 'tell me']):
        return IntentType.TUTOR
        
    return IntentType.GENERAL
