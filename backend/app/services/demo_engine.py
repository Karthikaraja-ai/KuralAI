"""
KuralAI Demonstration Mode Engine
Provides rich, high-fidelity academic tutoring and multilingual translation responses
when no external AI API key is configured.
"""
import re
from typing import Dict, Any, Optional, List
from ..models.schemas import IntentType, ConversationTurn

# --- TUTORING KNOWLEDGE BASE ---
TUTOR_KNOWLEDGE_BASE = {
    "artificial intelligence": {
        "concept": "Artificial Intelligence (AI)",
        "en": {
            "summary": "Artificial Intelligence is the simulation of human intelligence in machines programmed to think, learn, and solve problems like humans.",
            "example": "Think of Google Maps: it calculates the fastest route by analyzing real-time traffic, learning congestion patterns just like an experienced driver would.",
            "steps": [
                "Perception: Collecting data from the environment (cameras, sensors, text).",
                "Processing: Analyzing patterns using algorithms and mathematical models.",
                "Decision Making: Choosing the best action or prediction.",
                "Learning: Improving accuracy over time using feedback."
            ],
            "formula": "System Performance = f(Data Quality, Model Architecture, Training Feedback)",
            "practice": "Which of these is an example of AI: A traditional mechanical calculator or YouTube's recommendation algorithm?",
            "follow_ups": ["What is the difference between AI and Machine Learning?", "Can you give another real-world example?", "Explain AI in Tanglish."]
        },
        "ta": {
            "summary": "செயற்கை நுண்ணறிவு (Artificial Intelligence) என்பது மனிதனைப் போல சிந்தித்து, கற்றுக்கொண்டு, முடிவுகளை எடுக்கும் திறன் கொண்ட கணினி மென்பொருள் மற்றும் இயந்திரங்களின் தொழில்நுட்பமாகும்.",
            "example": "கூகுள் மேப்ஸ் (Google Maps) பயன்பாட்டை நினைத்துப் பாருங்கள்: போக்குவரத்து நெரிசலை உணர்ந்து, ஒரு அனுபவமுள்ள ஓட்டுநரைப் போல விரைவான வழியை நமக்குக் காட்டுகிறது.",
            "steps": [
                "உணர்தல் (Perception): சென்சார்கள் அல்லது தகவல்களைப் பெறுதல்.",
                "செயலாக்கம் (Processing): அல்காரிதம்கள் மூலம் தகவல்களை ஆராய்தல்.",
                "முடிவெடுத்தல் (Decision): சிறந்த முடிவை அல்லது கணிப்பை வழங்குதல்.",
                "கற்றல் (Learning): அனுபவத்தின் மூலம் தன்னைத்தானே மேம்படுத்திக்கொள்ளுதல்."
            ],
            "formula": "இயந்திர செயல்திறன் = f(தகவல் தரம், மாதிரி கட்டமைப்பு, கருத்து பின்னூட்டம்)",
            "practice": "யூடியூப் வீடியோ பரிந்துரைகள் செயற்கை நுண்ணறிவா அல்லது சாதாரண நிரலாக்கமா?",
            "follow_ups": ["மெஷின் லேர்னிங் என்றால் என்ன?", "இன்னொரு எளிய உதாரணம் தாருங்கள்.", "AI இன் வகைகள் என்னென்ன?"]
        },
        "tanglish": {
            "summary": "Artificial Intelligence (AI) na humans maadhiri think panni, learn panni, problems solve panna koodiya computer systems and software create panra technology.",
            "example": "Namma daily use panra Google Maps eduthukonga: real-time traffic analyse panni, oru experienced driver maadhiri fastest route ah suggest pannudhu.",
            "steps": [
                "Perception: Sensors and camera moolama input data gather pannudhu.",
                "Processing: Algorithms and math models use panni patterns kandupikkudhu.",
                "Decision Making: Best action or prediction edukkudhu.",
                "Learning: Experience and feedback moolama accuracy improve pannikidhu."
            ],
            "formula": "System Accuracy = f(Clean Data, Smart Model, Continuous Learning)",
            "practice": "YouTube recommendation algorithm AI ah illa normal software ah?",
            "follow_ups": ["Machine learning na enna?", "Innoru simple example sollu Kural.", "AI types pathi sollu."]
        }
    },
    "machine learning": {
        "concept": "Machine Learning (ML)",
        "en": {
            "summary": "Machine Learning is a subset of AI where systems automatically learn and improve from experience without being explicitly programmed for every single rule.",
            "example": "Email Spam Filters: Instead of writing 10,000 rules for spam, the filter learns from millions of emails marked as 'spam' or 'not spam' by users.",
            "steps": [
                "Data Collection: Gathering clean, labeled historical examples.",
                "Feature Extraction: Identifying key signals (e.g., words like 'win', 'cash').",
                "Model Training: Adjusting mathematical weights to minimize error.",
                "Inference: Predicting output on new, unseen data."
            ],
            "formula": "Prediction = Weights * Features + Bias",
            "practice": "If an algorithm learns to classify flowers from petal sizes, is it Supervised or Unsupervised learning?",
            "follow_ups": ["What is Supervised Learning?", "Give me another example.", "Machine learning na enna Tanglish la sollu."]
        },
        "ta": {
            "summary": "மெஷின் லேர்னிங் (Machine Learning) என்பது செயற்கை நுண்ணறிவின் ஒரு முக்கிய பிரிவு. இதில் கணினிக்கு ஒவ்வொரு விதியையும் நாம் நேரடியாக நிரல் செய்யாமல், முந்தைய தரவுகளிலிருந்து தானாகவே கற்றுக்கொள்ள வைக்கிறோம்.",
            "example": "மின்னஞ்சல் ஸ்பேம் ஃபில்டர் (Email Spam Filter): ஸ்பேம் மின்னஞ்சல்களின் பொதுவான வார்த்தைகளைக் கவனித்து, புதிய மின்னஞ்சல் ஸ்பேமா இல்லையா என்று தானாகவே தீர்மானிக்கிறது.",
            "steps": [
                "தரவு சேகரிப்பு (Data Collection): தரவுகளைச் சேகரித்தல்.",
                "மாதிரி பயிற்சி (Model Training): கணினிக்குத் தரவுகளைக் காட்டிப் பயிற்றுவித்தல்.",
                "மதிப்பீடு (Evaluation): மாதிரியின் துல்லியத்தைச் சோதித்தல்.",
                "கணிப்பு (Prediction): புதிய தகவல்களுக்கு விடையளித்தல்."
            ],
            "formula": "Prediction = Weights * Features + Bias",
            "practice": "சூப்பர்வைஸ்டு லேர்னிங் (Supervised Learning) மற்றும் அன்சூப்பர்வைஸ்டு லேர்னிங் வித்தியாசம் என்ன?",
            "follow_ups": ["சூப்பர்வைஸ்டு லேர்னிங் என்றால் என்ன?", "இன்னொரு நடைமுறை உதாரணம் கொடுங்கள்.", "Tanglish இல் விளக்குங்கள்."]
        },
        "tanglish": {
            "summary": "Machine Learning (ML) na AI-oda subfield. Idhula computer-ku ovvoru rule-um manually code pannama, data and past experience vechi adhuve automatic ah kathukkum.",
            "example": "Email Spam Filter paathurukingala: Lakhs of emails analyse panni, 'congratulations lottery' maadhiri words irundha adhuve spam folder-ku move pannidum.",
            "steps": [
                "Data Collection: Neraya clean sample data collect panrom.",
                "Model Training: Math formulas use panni patterns train panrom.",
                "Testing: New data kuduthu accuracy check panrom.",
                "Prediction: Real world la correct output tharum."
            ],
            "formula": "Prediction = Weights * Features + Bias",
            "practice": "ML la Supervised and Unsupervised learning-ku main difference enna?",
            "follow_ups": ["Supervised learning pathi sollu.", "Innoru practical example sollu.", "Python la ML eppadi start panradhu?"]
        }
    },
    "function": {
        "concept": "Functions in Programming",
        "en": {
            "summary": "A function is a reusable block of code that performs a specific task. You define it once, give it inputs (arguments), and it returns an output.",
            "example": "A kitchen blender: You give it fruit and milk (inputs), it blends them (function logic), and produces a smoothie (return value).",
            "steps": [
                "Definition: Use `def` keyword followed by function name.",
                "Parameters: Specify what values it takes inside parentheses.",
                "Execution Block: The indented operations to perform.",
                "Return Statement: Sending the result back to caller."
            ],
            "code": "def calculate_total(price, tax_rate):\n    # Reusable logic\n    total = price + (price * tax_rate)\n    return total\n\n# Calling the function\nprint(calculate_total(100, 0.18))  # Output: 118.0",
            "practice": "Write a Python function named `is_even(n)` that returns True if a number is even, and False otherwise.",
            "follow_ups": ["What are default parameters?", "Give me another example.", "Functions Tanglish la explain pannu."]
        },
        "ta": {
            "summary": "நிரலாக்கத்தில் ஃபங்ஷன் (Function) என்பது ஒரு குறிப்பிட்ட செயலைச் செய்ய வடிவமைக்கப்பட்ட, மீண்டும் மீண்டும் பயன்படுத்தக்கூடிய நிரல் குறியீட்டுத் தொகுதியாகும் (Reusable code block).",
            "example": "மிக்ஸி (Blender) போன்றது: பழங்களையும் பாலையும் உள்ளீடாகக் (Input) கொடுத்தால், அது அரைத்து சுவையான ஜூஸை வெளிப்பாடாகக் (Output) கொடுக்கிறது.",
            "steps": [
                "வரையறை (Definition): `def` மூலம் ஃபங்ஷன் பெயரை அறிவிப்பது.",
                "அளபுருக்கள் (Parameters): உள்ளீடுகளைப் பெறுவது.",
                "செயல்பாடு (Logic): குறியீட்டை இயக்குவது.",
                "விடை (Return): முடிவைத் திருப்பித் தருவது."
            ],
            "code": "def kootal(a, b):\n    # இரண்டு எண்களைக் கூட்டும் ஃபங்ஷன்\n    vidai = a + b\n    return vidai\n\nprint(kootal(5, 10))  # விடை: 15",
            "practice": "ஒரு எண்ணின் வர்க்கத்தை (square) கணக்கிடும் பைதான் ஃபங்ஷன் ஒன்றை எழுதுங்கள்.",
            "follow_ups": ["பைதானில் Lambda function என்றால் என்ன?", "இன்னொரு உதாரணம் தாருங்கள்.", "Return மற்றும் Print வித்தியாசம் என்ன?"]
        },
        "tanglish": {
            "summary": "Programming la Function na oru reusable code block. Oru vela-ya perform panna oru thadava code ezhudhitom na, ethana thadava venaalum call panni reuse pannikalam.",
            "example": "Mixie or Grinder maadhiri: Namma tomato & chilli potta (Inputs/Arguments), mixie grind panni Chutney tharum (Output/Return). Neenga thirumba thirumba manual-ah araikka thevailla!",
            "steps": [
                "Define pannanum: `def` keyword vechi function name podunga.",
                "Input pass pannanum: Brackets kulla parameters kudunga.",
                "Logic ezhudhanum: Enna work pannanumo adha indented lines la podunga.",
                "Return pannanum: Final answer-ah `return` keyword vechi send pannunga."
            ],
            "code": "def add_numbers(a, b):\n    # Reusable math logic\n    result = a + b\n    return result\n\n# Function call\nans = add_numbers(10, 25)\nprint(ans)  # Output: 35",
            "practice": "Oru number even ah odd ah nu check panra function ezhudha mudiyuma?",
            "follow_ups": ["Arguments vs Parameters enna difference?", "Innoru code example kaattu Kural.", "Tamil la explain pannu."]
        }
    },
    "data structures": {
        "concept": "Data Structures & Arrays",
        "en": {
            "summary": "A data structure is a specialized format for organizing, processing, retrieving, and storing data efficiently in computer memory.",
            "example": "An Array is like an egg carton: each compartment has a fixed index (0, 1, 2...), making it instantly accessible if you know the slot number.",
            "steps": [
                "Contiguous Memory: Elements stored side-by-side in RAM.",
                "Indexing: Access any element in constant time O(1).",
                "Insertion: Inserting at the beginning requires shifting elements O(n).",
                "Search: Linear search takes O(n), Binary search takes O(log n) when sorted."
            ],
            "code": "# Python List (Dynamic Array)\nmarks = [85, 92, 78, 95]\nprint('First student:', marks[0])  # O(1) Access",
            "practice": "What is the time complexity of looking up an element in an array by its index?",
            "follow_ups": ["What is a Linked List?", "Explain time complexity O(1) vs O(n).", "Tanglish la explain pannu."]
        },
        "ta": {
            "summary": "தரவுக் கட்டமைப்பு (Data Structure) என்பது கணினி நினைவகத்தில் தரவுகளை முறையாகச் சேமித்து, விரைவாகக் கையாளப் பயன்படும் அமைப்பாகும்.",
            "example": "அணி (Array) என்பது முட்டை வைக்கும் தட்டு போன்றது: ஒவ்வொரு முட்டைக்கும் குறிப்பிட்ட எண் (Index) இருப்பது போல, தரவுகளை வரிசையாகச் சேமிக்கும்.",
            "steps": [
                "வரிசை நினைவகம்: தரவுகள் அடுத்தடுத்து சேமிக்கப்படும்.",
                "சுட்டு எண் (Index): 0 வில் தொடங்கி குறிப்பிட்ட மதிப்பை உடனடியாக O(1) எடுக்கலாம்.",
                "தேடுதல்: தரவை வரிசையாகத் தேட O(n) நேரம் ஆகும்."
            ],
            "code": "numbers = [10, 20, 30]\nprint(numbers[0])  # 10 கிடைக்கும்",
            "practice": "Array மற்றும் Linked List இடையேயான முக்கிய வேறுபாடு என்ன?",
            "follow_ups": ["Linked List என்றால் என்ன?", "நேரச் சிக்கல்தன்மை (Time Complexity) என்றால் என்ன?", "Tanglish இல் விளக்குங்கள்."]
        },
        "tanglish": {
            "summary": "Data Structure na computer memory la data-va systematic ah store panni, fast ah retrieve panna use panra method.",
            "example": "Array na egg tray maadhiri: ovvoru slot-kum 0, 1, 2 nu index irukkum. Enna item entha slot-la irukku nu therinja direct ah O(1) speed la eduthukalam.",
            "steps": [
                "Continuous memory: Data memory la pakkathula pakkathula store aagum.",
                "Index base: 0 la start aagum index vechi O(1) fast access.",
                "Search time: Oru element theda O(n) linear search aagum."
            ],
            "code": "names = ['Kural', 'Arun', 'Priya']\nprint(names[0])  # Prints: Kural",
            "practice": "Array la first element add panna yen O(n) aagudhu nu theriyuma?",
            "follow_ups": ["Linked list na enna?", "Stack and Queue pathi sollu.", "Innoru practical example sollu."]
        }
    },
    "mathematics": {
        "concept": "Calculus & Derivatives in Mathematics",
        "en": {
            "summary": "In mathematics, a derivative measures how a function changes as its input changes—essentially representing the instantaneous rate of change or slope.",
            "example": "A car's speedometer: It doesn't show your average speed over the journey; it shows your exact rate of speed change at that exact split-second (dx/dt).",
            "steps": [
                "Ratio of change: Δy / Δx representing change in output over change in input.",
                "Limit concept: Taking the limit as Δx approaches 0.",
                "Power rule: If f(x) = x^n, then f'(x) = n * x^(n-1).",
                "Applications: Finding minimum cost, maximum efficiency, and machine learning gradient descent."
            ],
            "formula": "d/dx [x^n] = n * x^(n - 1)",
            "practice": "What is the derivative of f(x) = 3x^2 + 5x + 7 with respect to x?",
            "follow_ups": ["What is an integral?", "How are derivatives used in Machine Learning?", "Tanglish la explain pannu."]
        },
        "ta": {
            "summary": "கணிதத்தில் வகையீட்டுக்கெழு (Derivative) என்பது ஒரு மாறியில் ஏற்படும் மாற்றத்திற்கு ஏற்ப மற்றொரு மாறியில் ஏற்படும் உடனடி மாற்ற விகிதத்தை (Rate of change) அளவிடுவதாகும்.",
            "example": "வாகனத்தின் வேகமானி (Speedometer): பயணத்தின் சராசரி வேகத்தைக் காட்டாமல், அந்த குறிப்பிட்ட கணத்தில் ஏற்படும் உடனடி மாற்றத்தை dx/dt ஆகக் காட்டுகிறது.",
            "steps": [
                "மாற்ற விகிதம்: உள்ளீட்டு மாற்றத்திற்கு ஏற்ப வெளியீட்டில் ஏற்படும் மாற்றம் (Δy / Δx).",
                "எல்லை (Limit): Δx பூஜ்ஜியத்தை நோக்கி அணுகும் எல்லை மதிப்பு.",
                "அடுக்கு விதி (Power rule): f(x) = x^n எனில், f'(x) = n * x^(n-1)."
            ],
            "formula": "d/dx [x^n] = n * x^(n - 1)",
            "practice": "f(x) = x^3 என்பதன் வகையீடு என்ன?",
            "follow_ups": ["தொகையீடு (Integration) என்றால் என்ன?", "இன்னொரு நடைமுறை உதாரணம் தாருங்கள்.", "Tanglish இல் விளக்குங்கள்."]
        },
        "tanglish": {
            "summary": "Maths la Derivative na oru value maarum bothu innoru value entha speed la maarudhu nu measure panra instantaneous rate of change.",
            "example": "Bike speedometer eduthukonga: Full journey-oda average speed solladhu, andha exact second la unga speed evlo accelerate aagudhu (dx/dt) nu kaatum.",
            "steps": [
                "Rate of change: Δy / Δx output change divided by input change.",
                "Limit concept: Time gap (Δx) almost zero aagum pothu calculate panradhu.",
                "Power rule formula: x^n derivative n * x^(n-1)."
            ],
            "formula": "d/dx [x^n] = n * x^(n - 1)",
            "practice": "f(x) = 5x^2 oda derivative enna varum?",
            "follow_ups": ["Integral na enna Kural?", "ML Gradient Descent la derivative epdi use aagudhu?", "Simple Tamil script la sollu."]
        }
    },
    "digital electronics": {
        "concept": "Logic Gates in Digital Electronics",
        "en": {
            "summary": "Logic gates are the fundamental building blocks of digital electronic circuits, taking binary inputs (0 or 1) and producing a single binary output based on boolean logic.",
            "example": "A bank vault door: It requires both the manager's key AND the guard's code to open—an exact real-world AND gate.",
            "steps": [
                "AND Gate: Output is HIGH (1) only if ALL inputs are 1.",
                "OR Gate: Output is HIGH (1) if AT LEAST ONE input is 1.",
                "NOT Gate: Inverts the input (0 becomes 1, 1 becomes 0)."
            ],
            "formula": "Y = A · B (AND) | Y = A + B (OR) | Y = A' (NOT)",
            "practice": "If A=1 and B=0, what is the output of an XOR gate?",
            "follow_ups": ["What is a NAND gate?", "Explain Flip-Flops in electronics.", "Tanglish la sollu."]
        },
        "ta": {
            "summary": "டிஜிட்டல் எலக்ட்ரானிக்ஸில் லாஜிக் கேட் (Logic Gate) என்பது இரும எண்களைக் (0 மற்றும் 1) கொண்டு தர்க்கரீதியான முடிவுகளை எடுக்கும் மின்னணு சுற்றுகளின் அடிப்படை அமைப்பாகும்.",
            "example": "வங்கி பாதுகாப்பு பெட்டகம்: மேலாளரின் சாவி மற்றும் காவலாளியின் கடவுச்சொல் இரண்டும் (AND) இருந்தால் மட்டுமே திறக்கும்.",
            "steps": [
                "AND கேட்: அனைத்து உள்ளீடுகளும் 1 ஆக இருந்தால் மட்டுமே வெளியீடு 1.",
                "OR கேட்: ஏதேனும் ஒரு உள்ளீடு 1 ஆக இருந்தாலும் வெளியீடு 1.",
                "NOT கேட்: உள்ளீட்டை தலைகீழாக மாற்றும் (0 வை 1 ஆக, 1 ஐ 0 வாக)."
            ],
            "formula": "Y = A · B (AND) | Y = A + B (OR)",
            "practice": "NAND கேட் ஏன் யுனிவர்சல் கேட் என அழைக்கப்படுகிறது?",
            "follow_ups": ["Universal logic gates எவை?", "இன்னொரு நடைமுறை உதாரணம் தாருங்கள்.", "Tanglish இல் விளக்குங்கள்."]
        },
        "tanglish": {
            "summary": "Digital Electronics la Logic Gates na binary signals (0 or 1 / OFF or ON) vechi boolean decision edukkara fundamental circuit components.",
            "example": "ATM Machine maadhiri: Unga ATM Card irukkanum AND correct PIN poda vendum (AND gate logic) — appo dhaan cash varum!",
            "steps": [
                "AND gate: Rendu inputs-um 1 (True) ah irundha dhaan output 1.",
                "OR gate: Edhavadhu oru input 1 ah irundhaalum output 1 varum.",
                "NOT gate: Inverter: 0 kudutha 1 tharum, 1 kudutha 0 tharum."
            ],
            "formula": "Y = A · B (AND) | Y = A + B (OR) | Y = A' (NOT)",
            "practice": "A=1, B=1 irundha NAND gate output enna varum?",
            "follow_ups": ["XOR gate na enna Kural?", "Half Adder circuit pathi sollu.", "Innoru practical example."]
        }
    }
}

# --- TRANSLATION DICTIONARY & PATTERNS ---
SAMPLE_TRANSLATIONS = {
    "knowledge is power": {
        "ta": "அறிவே ஆற்றல் (Knowledge is power)",
        "tanglish": "Arive aatral (Arive power)",
        "en": "Knowledge is power"
    },
    "education is the most powerful weapon": {
        "ta": "கல்வியே நீங்கள் உலகத்தை மாற்றப் பயன்படுத்தக்கூடிய மிக சக்திவாய்ந்த ஆயுதம்.",
        "tanglish": "Education dhaan indha ulagatha maatha use panna koodiya most powerful weapon.",
        "en": "Education is the most powerful weapon which you can use to change the world."
    },
    "practice makes perfect": {
        "ta": "தொடர் பயிற்சியே முழுமையான வெற்றியைத் தரும்.",
        "tanglish": "Thodarndhu practice panna dhaan perfect ah vara mudiyum.",
        "en": "Practice makes a person perfect."
    },
    "hello how are you": {
        "ta": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
        "tanglish": "Vanakkam, neenga epdi irukinga?",
        "en": "Hello, how are you?"
    },
    "this programming concept is confusing": {
        "ta": "இந்த நிரலாக்கக் கருத்து எனக்குக் குழப்பமாக இருக்கிறது.",
        "tanglish": "Indha programming concept enakku konjam confuse aagudhu.",
        "en": "This programming concept is confusing to me."
    },
    "செயற்கை நுண்ணறிவு": {
        "en": "Artificial Intelligence (AI)",
        "tanglish": "Artificial Intelligence (AI)",
        "ta": "செயற்கை நுண்ணறிவு"
    },
    "அறிவே ஆற்றல்": {
        "en": "Knowledge is power.",
        "tanglish": "Arive aatral (Knowledge is power).",
        "ta": "அறிவே ஆற்றல்"
    }
}

def extract_translation_phrase(message: str) -> str:
    """Extracts quoted text or key phrase to translate."""
    # Look for quotes: 'text' or "text"
    match = re.search(r'["\']([^"\']+)["\']', message)
    if match:
        return match.group(1).strip()
    
    # Check for phrases like: translate X into Y
    cleaned = re.sub(r'^(please\s+)?(can you\s+)?translate\s+', '', message, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s+into\s+(tamil|english|tanglish).*$', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s+(tamil|english|tanglish)\s+la\s+translate.*$', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s+tamil\s+la\s+enna\??$', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s+english\s+la\s+enna\??$', '', cleaned, flags=re.IGNORECASE)
    return cleaned.strip()

def match_tutor_topic(query: str) -> str:
    q = query.lower()
    if any(k in q for k in ["artificial intelligence", "செயற்கை நுண்ணறிவு", "ai na enna", "what is ai", "ai explain"]):
        return "artificial intelligence"
    if any(k in q for k in ["machine learning", "மெஷின் லேர்னிங்", "ml na enna", "what is ml", "machine learning na"]):
        return "machine learning"
    if any(k in q for k in ["function", "functions", "ஃபங்ஷன்", "function na enna", "def in python"]):
        return "function"
    if any(k in q for k in ["data structure", "array", "அணி", "linked list", "arrays"]):
        return "data structures"
    if any(k in q for k in ["math", "derivative", "derivatives", "calculus", "வகையீடு", "கணக்கு", "integral"]):
        return "mathematics"
    if any(k in q for k in ["logic gate", "electronics", "digital", "and gate", "or gate", "லாஜிக்"]):
        return "digital electronics"
    return "general_concept"

def handle_demo_translation(message: str, target_lang: str) -> Dict[str, Any]:
    phrase = extract_translation_phrase(message)
    phrase_lower = phrase.lower().strip('.!?,')
    
    # Check dictionary
    matched = None
    for key, trans_map in SAMPLE_TRANSLATIONS.items():
        if key in phrase_lower or phrase_lower in key:
            matched = trans_map
            break
            
    if matched:
        dest_lang = target_lang if target_lang in ["ta", "tanglish", "en"] else "ta"
        result_text = matched.get(dest_lang, matched.get("ta", phrase))
        return {
            "original_text": phrase,
            "translated_text": result_text,
            "detected_source": "en" if not re.search(r'[\u0B80-\u0BFF]', phrase) else "ta",
            "target_language": dest_lang,
            "is_demo_mode": True,
            "reply": f"**Translation ({dest_lang.upper()}):**\n\n{result_text}"
        }
    
    # Fallback translation for demo mode
    if target_lang == "ta":
        trans = f"'{phrase}' என்பதன் தமிழ் மொழியாக்கம்: '{phrase}' (விளக்கம்: கொடுக்கப்பட்ட வாக்கியத்தின் தமிழ் வடிவம்)."
    elif target_lang == "tanglish":
        trans = f"'{phrase}' ah Tanglish la: '{phrase}' (Meaning: simple Tanglish translation)."
    else:
        trans = f"English translation for '{phrase}': '{phrase}'"
        
    return {
        "original_text": phrase,
        "translated_text": trans,
        "detected_source": "auto",
        "target_language": target_lang,
        "is_demo_mode": True,
        "reply": f"**Translation ({target_lang.upper()}):**\n\n{trans}"
    }

def handle_demo_tutor(message: str, target_lang: str, is_follow_up: bool = False, history: Optional[List[ConversationTurn]] = None) -> Dict[str, Any]:
    topic_key = match_tutor_topic(message)
    
    # If it's a follow-up, check if history mentions another topic
    if is_follow_up and history:
        for turn in reversed(history):
            if turn.role == "user":
                found = match_tutor_topic(turn.content)
                if found != "general_concept":
                    topic_key = found
                    break

    # If general concept in demo mode
    if topic_key == "general_concept":
        concept_title = message.strip().rstrip("?.!")
        if target_lang == "ta":
            reply = (
                f"### {concept_title} — கற்றல் விளக்கம்\n\n"
                f"**அறிமுகம்:** '{concept_title}' என்பது ஒரு முக்கியமான கல்விக் கருத்து.\n\n"
                f"**நடைமுறை உதாரணம்:** நிஜ வாழ்க்கையில் நாம் தினசரி சந்திக்கும் சூழ்நிலைகளை போன்றது; "
                f"ஒவ்வொரு படிநிலையாகப் புரிந்து கொண்டால் மிக எளிதாக இருக்கும்.\n\n"
                f"**படிநிலைகள்:**\n"
                f"1. அடிப்படைக் கோட்பாட்டை அடையாளம் காணுதல்.\n"
                f"2. முக்கிய மாறிகள் மற்றும் தர்க்கத்தை வரிசைப்படுத்துதல்.\n"
                f"3. நடைமுறைப் பயன்பாடுகளில் சோதித்துப் பார்த்தல்.\n\n"
                f"*(குறிப்பு: விரிவான நேரடி விளக்கங்களுக்கு GEMINI_API_KEY அல்லது OPENAI_API_KEY ஐ .env கோப்பில் இணைக்கவும்.)*"
            )
        elif target_lang == "tanglish":
            reply = (
                f"### {concept_title} — Simple Explanation\n\n"
                f"**Core Concept:** '{concept_title}' pathi simple ah paapom.\n\n"
                f"**Everyday Example:** Namma daily life la oru process step-by-step ah follow panra maadhiri dhaan. "
                f"Logic purinjukitta romba easy!\n\n"
                f"**Key Steps:**\n"
                f"1. Basic concept and terminology therinjukanum.\n"
                f"2. Formula or code logic apply pannanum.\n"
                f"3. Practical examples vechi practice pannanum.\n\n"
                f"*(Note: Deep dynamic AI answers generate panna, .env file la GEMINI_API_KEY add pannikonga.)*"
            )
        else:
            reply = (
                f"### {concept_title} — Concept Overview\n\n"
                f"**Core Concept:** '{concept_title}' is an important academic topic.\n\n"
                f"**Everyday Analogy:** Consider how standard everyday workflows operate systematically; "
                f"breaking down the problem into smaller sub-steps makes the underlying logic clear.\n\n"
                f"**Step-by-Step Breakdown:**\n"
                f"1. Understand the core principles and definitions.\n"
                f"2. Analyze the input parameters and operational rules.\n"
                f"3. Apply to practical problem sets and verify results.\n\n"
                f"*(Note: To unlock live multi-turn dynamic explanations for any topic, add GEMINI_API_KEY or OPENAI_API_KEY to your .env file.)*"
            )
        return {
            "concept": concept_title,
            "reply": reply,
            "everyday_example": "Real-world systematic workflow analogy",
            "steps": ["Understand principles", "Analyze inputs", "Apply and verify"],
            "code_or_formula": None,
            "practice_question": f"How would you apply {concept_title} in practice?",
            "follow_up_suggestions": ["Give me another example.", "Explain in Tanglish.", "Translate into Tamil."],
            "is_demo_mode": True
        }

    topic_data = TUTOR_KNOWLEDGE_BASE[topic_key]
    lang_key = target_lang if target_lang in ["ta", "tanglish", "en"] else "en"
    content = topic_data.get(lang_key, topic_data["en"])
    
    if is_follow_up:
        if lang_key == "tanglish":
            reply = (
                f"### Innoru Perspective: {topic_data['concept']}\n\n"
                f"Kandippa! Innoru daily-life example paapom:\n"
                f"**Real-world scenario:** {content['example']}\n\n"
                f"**Key takeaway:** Step-by-step logic purinjukitta easy:\n"
                + "\n".join([f"- {s}" for s in content['steps']])
                + f"\n\n**Quick Question:** {content['practice']}"
            )
        elif lang_key == "ta":
            reply = (
                f"### {topic_data['concept']} - கூடுதல் விளக்கம் மற்றும் உதாரணம்\n\n"
                f"நிச்சயமாக! மற்றொரு நடைமுறை உதாரணத்தைப் பார்ப்போம்:\n"
                f"**நடைமுறை உதாரணம்:** {content['example']}\n\n"
                f"**முக்கிய படிகள்:**\n"
                + "\n".join([f"- {s}" for s in content['steps']])
                + f"\n\n**சுய மதிப்பீட்டுக் கேள்வி:** {content['practice']}"
            )
        else:
            reply = (
                f"### Additional Perspective & Example: {topic_data['concept']}\n\n"
                f"Here is another clear perspective:\n"
                f"**Everyday Example:** {content['example']}\n\n"
                f"**Key Steps:**\n"
                + "\n".join([f"- {s}" for s in content['steps']])
                + f"\n\n**Practice Question:** {content['practice']}"
            )
    else:
        if lang_key == "tanglish":
            reply = (
                f"### {topic_data['concept']} — Simple Explanation\n\n"
                f"{content['summary']}\n\n"
                f"**Everyday Example:**\n{content['example']}\n\n"
                f"**Step-by-Step Breakdown:**\n"
                + "\n".join([f"1. {s}" for s in content['steps']])
            )
            if "code" in content:
                reply += f"\n\n**Code Example:**\n```python\n{content['code']}\n```"
            reply += f"\n\n**Practice Question:** {content['practice']}"
        elif lang_key == "ta":
            reply = (
                f"### {topic_data['concept']} — எளிய விளக்கம்\n\n"
                f"{content['summary']}\n\n"
                f"**நடைமுறை உதாரணம்:**\n{content['example']}\n\n"
                f"**படிநிலைகள்:**\n"
                + "\n".join([f"1. {s}" for s in content['steps']])
            )
            if "code" in content:
                reply += f"\n\n**குறியீட்டு மாதிரி (Code):**\n```python\n{content['code']}\n```"
            reply += f"\n\n**பயிற்சி வினா:** {content['practice']}"
        else:
            reply = (
                f"### {topic_data['concept']} — Simple Academic Explanation\n\n"
                f"{content['summary']}\n\n"
                f"**Everyday Example:**\n{content['example']}\n\n"
                f"**How It Works (Step-by-Step):**\n"
                + "\n".join([f"1. {s}" for s in content['steps']])
            )
            if "code" in content:
                reply += f"\n\n**Code Example:**\n```python\n{content['code']}\n```"
            reply += f"\n\n**Practice Question:** {content['practice']}"

    return {
        "concept": topic_data["concept"],
        "reply": reply,
        "everyday_example": content["example"],
        "steps": content["steps"],
        "code_or_formula": content.get("code") or content.get("formula"),
        "practice_question": content.get("practice"),
        "follow_up_suggestions": content.get("follow_ups", []),
        "is_demo_mode": True
    }

def handle_demo_general(message: str, target_lang: str) -> Dict[str, Any]:
    if target_lang == "ta":
        greeting = (
            "வணக்கம்! நான் குரல் (Kural), உங்கள் கல்வி மற்றும் மொழித் தோழன். "
            "பாடச் சந்தேகங்கள் கேட்கலாம் அல்லது வாக்கியங்களை மொழிபெயர்க்கலாம். "
            "ஆங்கிலம், தமிழ் அல்லது Tanglish இல் பேசுங்கள், ஒன்றாகக் கற்போம்!"
        )
    elif target_lang == "tanglish":
        greeting = (
            "Vanakkam! Naan Kural, unga learning and language companion. "
            "Enkitta doubts kekkalam, illana translations pannikkalam. "
            "English, Tamil, Tanglish — edhula venaalum pesunga, serndhu padikkalam!"
        )
    else:
        greeting = (
            "Vanakkam! I'm Kural, your personal learning and language companion. "
            "Ask me academic doubts or request translations across English, Tamil, and Tanglish. "
            "Feel free to speak or type — let's learn together!"
        )
        
    return {
        "reply": greeting,
        "is_demo_mode": True,
        "follow_up_suggestions": [
            "Explain artificial intelligence in simple words.",
            "Python la function na enna?",
            "Translate 'Knowledge is power' into Tamil.",
            "செயற்கை நுண்ணறிவு என்றால் என்ன?"
        ]
    }
