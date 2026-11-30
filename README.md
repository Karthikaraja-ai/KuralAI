# KuralAI — Your Voice. Your Language. Your Learning Companion.

> **"Vanakkam! I'm Kural, your personal learning and language companion. Ask me anything, clear your doubts, or translate something across Tamil, English, and Tanglish. Let's learn together!"**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React_18-61DAFB?logo=react)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6?logo=typescript)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Styling-Tailwind_CSS-38B2AC?logo=tailwind-css)](https://tailwindcss.com/)
[![Docker](https://img.shields.io/badge/Deployment-Docker_Compose-2496ED?logo=docker)](https://www.docker.com/)

---

## 1. Project Vision

**KuralAI** is an intelligent, voice-first AI companion crafted specifically for Indian college and university students.

Indian students studying technical subjects often face a language gap: while textbooks and exams are in English, students naturally think and communicate in **Tamil** or **Tanglish** (Tamil written phonetically using English letters). 

KuralAI eliminates this barrier by unifying two vital capabilities into a single, cohesive voice assistant named **Kural**:

1. **AI Tutor:** Explains academic concepts (Computer Science, Mathematics, Machine Learning, Data Structures, Digital Electronics) through simple, step-by-step logic, relatable Indian analogies, and code snippets.
2. **AI Translator:** Accurately translates sentences, words, educational content, and technical jargon between **English**, **Tamil**, and **Tanglish** while preserving original context and technical fidelity.

Students interact with the same friendly, patient assistant for both tutoring and translation without switching modes or apps.

---

## 2. Language Intelligence

Kural understands and communicates fluently across three linguistic styles:

| Communication Style | Capabilities | Relatable Example |
| :--- | :--- | :--- |
| **English** | Spoken and written academic English, breaking down dense technical jargon into clear, student-friendly terms. | *"Explain artificial intelligence in simple words."* |
| **Tamil (தமிழ்)** | Native Tamil script understanding and generation, translating concepts into natural Tamil without distorting technical accuracy. | *"செயற்கை நுண்ணறிவு என்றால் என்ன?"* |
| **Tanglish** | Romanized Tamil mixed with English. Preserves familiar technical keywords (*function*, *variable*, *loop*, *memory*) while using natural colloquial Tamil sentence flow. | *"Python la function na enna? Epdi use panradhu?"* |

### Dynamic Language Switching
A unified language selector (`Auto Detect`, `English`, `Tamil`, `Tanglish`) allows students to switch response language at any time during an active conversation without losing session history.

---

## 3. The Kural Voice Assistant Interface

Kural features an accessible, voice-first design aligned with modern UI/UX design discipline:
- **Central Animated Microphone:** Start and stop recording with clear visual feedback.
- **Live Recording Indicator & Audio Preview:** Real-time speech transcription preview with an **Edit / Confirm / Send** bar so students can inspect or fix transcriptions before sending.
- **Browser Speech Synthesis (TTS):** Natural speech playback with voice selection (Tamil `ta-IN` and Indian English `en-IN`), play/pause/stop audio controls, and audio-cleaned text synthesis.
- **Text Input Alternative:** Fully-featured hybrid text input for students in quiet or noisy environments.
- **Session Continuity:** Follow-up questions work naturally (e.g., *"Give another example"*, *"Explain that again in Tanglish"*).

---

## 4. Architecture Overview

```
                      ┌────────────────────────────────────────┐
                      │            KuralAI Frontend            │
                      │  (React 18 + TypeScript + Vite + CSS)  │
                      └───────┬────────────────────────▲───────┘
                              │                        │
                       Speech Recognition       Speech Synthesis
                       & User Inputs            & Audio Playback
                              │                        │
                              ▼                        │
                      ┌────────────────────────────────┴───────┐
                      │          FastAPI Backend Engine        │
                      │               (Python 3.12)            │
                      └───────┬────────────────────────────────┘
                              │
             ┌────────────────┼────────────────┐
             ▼                ▼                ▼
     ┌───────────────┐┌───────────────┐┌───────────────┐
     │ Intent Router ││Language Engine││Session Storage│
     │(Tutor/Trans/  ││ (Unicode Ta / ││ (SQLite DB:   │
     │  Follow-up)   ││Tanglish Lexer)││ conversation) │
     └───────┬───────┘└───────┬───────┘└───────────────┘
             └────────────────┼────────────────┘
                              ▼
                      ┌────────────────┐
                      │  AI Provider   │
                      └───────┬────────┘
             ┌────────────────┴────────────────┐
             ▼                                 ▼
┌─────────────────────────┐       ┌─────────────────────────┐
│ High-Fidelity Demo Mode │       │    External Live LLM    │
│  (Zero API Key Required │       │   (Gemini API / OpenAI) │
│   Runs 100% Locally)    │       │  (Configured via .env)  │
└─────────────────────────┘       └─────────────────────────┘
```

---

## 5. Demonstration Scenarios

KuralAI is pre-programmed to handle all 7 hackathon demonstration scenarios right out of the box in Demonstration Mode:

1. **Scenario 1 — English Tutoring:**
   - *Student:* `"Explain artificial intelligence in simple words."`
   - *Kural:* Explains AI with a Google Maps analogy, breaks down the steps, provides a practice check, and speaks the reply aloud.
2. **Scenario 2 — Tamil Tutoring:**
   - *Student:* `"செயற்கை நுண்ணறிவு என்றால் என்ன?"`
   - *Kural:* Responds in native Tamil script with clear academic explanations.
3. **Scenario 3 — Tanglish Tutoring:**
   - *Student:* `"Python la function na enna?"`
   - *Kural:* Explains functions in natural Tanglish using an everyday mixie/blender analogy and reusable code snippet.
4. **Scenario 4 — Multilingual Translation:**
   - *Student:* `"Translate 'Knowledge is power' into Tamil."`
   - *Kural:* Translates to *"அறிவே ஆற்றல் (Knowledge is power)"* and provides audio playback.
5. **Scenario 5 — Voice-to-English Translation:**
   - *Student:* Speaks a Tamil/Tanglish phrase and asks for English translation.
6. **Scenario 6 — Contextual Follow-Up:**
   - *Student:* `"Give me another example."`
   - *Kural:* Remembers previous topic and provides an alternate perspective with further questions.
7. **Scenario 7 — Zero API Key Demonstration Mode:**
   - The application starts with zero setup, displays the `Demo mode` badge, and executes all tutoring and translation logic without requiring external paid services.

---

## 6. Quick Start with Docker (Recommended)

Start the entire application with a single command:

```bash
docker compose up --build
```

- **Frontend Application:** Open [http://localhost:5173](http://localhost:5173) in your browser.
- **Backend API & Health Check:** [http://localhost:8000/health](http://localhost:8000/health)
- **API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)

To stop the containers:
```bash
docker compose down
```

---

## 7. Local Development Setup

### Backend (FastAPI)
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python run.py
```
Backend will start at `http://localhost:8000`.

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Frontend will be available at `http://localhost:5173`.

---

## 8. Verification & Test Suite

Run the automated test suite verifying language detection, intent classification, speech text formatting, and all core scenarios:

```bash
python backend/tests/run_tests.py
```

All 7 test stages run offline without external dependencies.

---

## 9. Environment Configuration

KuralAI works out of the box without any `.env` file!

To enable live Gemini API generation, copy `.env.example` to `.env` and insert your API key:

```bash
cp .env.example .env
```

```env
# Optional External LLM Key
GEMINI_API_KEY=your_gemini_api_key_here
PORT=8000
FRONTEND_PORT=5173
```

---

## 10. Hackathon Requirements Checklist

- [x] **Public GitHub Repository Ready:** Clean repository structure with `.gitignore` and `.env.example`.
- [x] **Original Codebase:** Over 1,000 lines of original Python and TypeScript code.
- [x] **One-Command Docker Compose:** Valid `docker-compose.yml` launches both frontend and backend.
- [x] **Zero Secret Dependencies:** Starts out-of-the-box in Demonstration Mode with zero API keys.
- [x] **Voice-First Interaction:** Web Speech Recognition with transcript edit/confirm and Speech Synthesis playback.
- [x] **Tamil, English & Tanglish:** High-accuracy language detection and natural colloquial tone for Indian students.
- [x] **Unified Companion Identity:** One single companion named Kural handles both tutoring and translation.

---

## License
MIT License. Built for Indian students with ❤️ by the KuralAI Team.
