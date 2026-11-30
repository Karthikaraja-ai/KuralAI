import React, { useState, useEffect, useCallback } from 'react';
import { Header } from './components/Header';
import { LanguageSelector } from './components/LanguageSelector';
import { MessageList } from './components/MessageList';
import { VoiceInputBar } from './components/VoiceInputBar';
import { useSpeechRecognition } from './hooks/useSpeechRecognition';
import { useSpeechSynthesis } from './hooks/useSpeechSynthesis';
import { sendChatMessage, checkHealth } from './services/api';
import { ConversationTurn, HealthStatus, LanguageCode } from './types';

export const App: React.FC = () => {
  const [messages, setMessages] = useState<ConversationTurn[]>([]);
  const [targetLanguage, setTargetLanguage] = useState<LanguageCode>('auto');
  const [isLoading, setIsLoading] = useState(false);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [sessionId] = useState(() => `session-${Date.now()}`);

  const speechRec = useSpeechRecognition();
  const speechSynthesis = useSpeechSynthesis();

  // Load health check on mount
  useEffect(() => {
    checkHealth()
      .then(setHealth)
      .catch((err) => {
        console.warn('Backend health check error:', err);
        // Fallback default state
        setHealth({
          status: 'offline',
          version: '1.0.0',
          app_name: 'KuralAI',
          is_demo_mode: true,
          ai_provider: 'Local High-Fidelity Demo Engine',
        });
      });
  }, []);

  const handleSendMessage = useCallback(
    async (text: string) => {
      if (!text.trim() || isLoading) return;

      const userTurn: ConversationTurn = {
        role: 'user',
        content: text.trim(),
        language: targetLanguage,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, userTurn]);
      setIsLoading(true);

      try {
        const response = await sendChatMessage(text, targetLanguage, messages, sessionId);

        const assistantTurn: ConversationTurn = {
          role: 'assistant',
          content: response.reply,
          audioText: response.audio_text,
          intent: response.intent,
          language: response.response_language,
          isDemoMode: response.is_demo_mode,
          everydayExample: response.everyday_example,
          steps: response.steps,
          codeOrFormula: response.code_or_formula,
          practiceQuestion: response.practice_question,
          followUpSuggestions: response.follow_up_suggestions,
          timestamp: new Date().toISOString(),
        };

        setMessages((prev) => [...prev, assistantTurn]);

        // Auto-play spoken response if speech synthesis is supported
        if (response.audio_text) {
          const turnId = `turn-${messages.length + 1}`;
          speechSynthesis.speak(response.audio_text, response.response_language, turnId);
        }
      } catch (err: unknown) {
        const errorTurn: ConversationTurn = {
          role: 'assistant',
          content:
            err instanceof Error
              ? `Sorry, I ran into an error: ${err.message}. Please try again.`
              : 'An unexpected error occurred. Please verify backend connection.',
          intent: 'general',
          language: 'en',
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errorTurn]);
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, targetLanguage, messages, sessionId, speechSynthesis]
  );

  const handleClearSession = () => {
    speechSynthesis.stop();
    speechRec.stopListening();
    speechRec.resetTranscript();
    setMessages([]);
  };

  return (
    <div className="flex flex-col h-screen bg-zinc-50 font-sans">
      <Header
        health={health}
        onClearSession={handleClearSession}
        hasMessages={messages.length > 0}
      />

      <div className="max-w-4xl mx-auto w-full px-4 pt-2">
        <LanguageSelector selected={targetLanguage} onChange={setTargetLanguage} />
      </div>

      <main className="flex-1 overflow-y-auto flex flex-col">
        <MessageList
          messages={messages}
          isLoading={isLoading}
          isSpeaking={speechSynthesis.isSpeaking}
          currentSpeakingId={speechSynthesis.currentSpeakingId}
          onSpeak={speechSynthesis.speak}
          onStopSpeak={speechSynthesis.stop}
          onSelectPrompt={(prompt) => {
            handleSendMessage(prompt);
          }}
        />
      </main>

      <VoiceInputBar
        isListening={speechRec.isListening}
        transcript={speechRec.transcript}
        interimTranscript={speechRec.interimTranscript}
        isSupported={speechRec.isSupported}
        error={speechRec.error}
        isLoading={isLoading}
        targetLanguage={targetLanguage}
        onStartListening={() => speechRec.startListening(targetLanguage)}
        onStopListening={speechRec.stopListening}
        onResetTranscript={speechRec.resetTranscript}
        onSubmit={handleSendMessage}
      />
    </div>
  );
};

export default App;
