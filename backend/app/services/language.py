import re
from typing import Tuple

TAMIL_UNICODE_PATTERN = re.compile(r'[\u0B80-\u0BFF]')

TANGLISH_MARKERS = [
    r'\benna\b', r'\bennanu\b', r'\beppadi\b', r'\bepdi\b', r'\bpannu\b', r'\bpannunga\b',
    r'\bpanna\b', r'\bsolren\b', r'\bsollu\b', r'\bsollunga\b', r'\bpuriyala\b', r'\bpuriyudha\b',
    r'\bromba\b', r'\bidhu\b', r'\badhu\b', r'\birukku\b', r'\biruku\b', r'\billai\b', r'\billa\b',
    r'\bvenum\b', r'\bvenaam\b', r'\bpaaru\b', r'\bpathu\b', r'\btheriyuma\b', r'\btheriyala\b',
    r'\bavanga\b', r'\bnaan\b', r'\bneenga\b', r'\bnalla\b', r'\bkonjam\b', r'\bvaanga\b',
    r'\bunga\b', r'\benga\b', r'\bvanakkam\b', r'\bnandri\b', r'\bseri\b', r'\bodane\b',
    r'\bku\b', r'\bla\b', r'\boda\b', r'\bah\b', r'\bnu\b', r'\bdhaan\b', r'\bdhaana\b'
]
TANGLISH_REGEX = re.compile('|'.join(TANGLISH_MARKERS), re.IGNORECASE)

def detect_language(text: str) -> str:
    """
    Detects whether text is 'ta' (Tamil script), 'tanglish' (romanized Tamil words),
    or 'en' (standard English).
    """
    if not text or not text.strip():
        return "en"
    
    clean = text.strip()
    
    # 1. Check for Tamil script (any substantial Tamil unicode characters)
    tamil_chars = TAMIL_UNICODE_PATTERN.findall(clean)
    if len(tamil_chars) > 0 and len(tamil_chars) / max(len(clean.replace(" ", "")), 1) > 0.15:
        return "ta"
    
    # 2. Check for Tanglish lexical markers
    matches = TANGLISH_REGEX.findall(clean)
    if len(matches) >= 1:
        return "tanglish"
        
    return "en"

def resolve_target_language(requested: str, input_text: str) -> str:
    """
    Resolves the actual target response language given user selection ('auto', 'en', 'ta', 'tanglish')
    and the detected language of input_text.
    """
    if requested and requested.lower() != "auto":
        return requested.lower()
    
    detected = detect_language(input_text)
    return detected

def prepare_speech_text(text: str, language: str) -> str:
    """
    Cleans markdown formatting, code blocks, bullet points, and math symbols
    so browser SpeechSynthesis sounds natural and smooth.
    """
    # Remove code blocks
    cleaned = re.sub(r'```[\s\S]*?```', ' Code snippet provided below. ', text)
    # Remove inline code backticks
    cleaned = re.sub(r'`([^`]+)`', r'\1', cleaned)
    # Remove markdown headers and asterisks
    cleaned = re.sub(r'#+\s*', '', cleaned)
    cleaned = re.sub(r'\*\*([^*]+)\*\*', r'\1', cleaned)
    cleaned = re.sub(r'\*([^*]+)\*', r'\1', cleaned)
    # Remove markdown links [text](url)
    cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', cleaned)
    # Remove markdown bullets and numbering
    cleaned = re.sub(r'^\s*[-*•]\s+', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'^\s*\d+\.\s+', '', cleaned, flags=re.MULTILINE)
    # Normalize multiple whitespace
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned
