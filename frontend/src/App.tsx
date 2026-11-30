import React, { useState, useEffect, useCallback } from 'react';
import { Header } from './components/Header';
import { LanguageSelector } from './components/LanguageSelector';
import { MessageList } from './components/MessageList';
import { VoiceInputBar } from './components/VoiceInputBar';
import { LandingPage } from './components/LandingPage';
import { AuthModal } from './components/AuthModal';
import { Sidebar } from './components/Sidebar';
import { useSpeechRecognition } from './hooks/useSpeechRecognition';
import { useSpeechSynthesis } from './hooks/useSpeechSynthesis';
import {
  checkHealth,
  getCurrentUser,
  logoutUser,
  listConversations,
  createConversation,
  getConversation,
  renameConversation,
  deleteConversation,
  sendConversationChat,
  sendChatMessage,
} from './services/api';
import {
  ConversationSummary,
  ConversationTurn,
  HealthStatus,
  LanguageCode,
  User,
} from './types';

export const App: React.FC = () => {
  // Navigation & User State
  const [view, setView] = useState<'landing' | 'dashboard'>('landing');
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [authModalMode, setAuthModalMode] = useState<'login' | 'register'>('login');

  // Dashboard & Conversation State
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ConversationTurn[]>([]);
  const [targetLanguage, setTargetLanguage] = useState<LanguageCode>('auto');
  const [isLoading, setIsLoading] = useState(false);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [sessionId] = useState(() => `session-${Date.now()}`);
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  const speechRec = useSpeechRecognition();
  const speechSynthesis = useSpeechSynthesis();

  // Load initial health check and user session on mount
  useEffect(() => {
    checkHealth()
      .then(setHealth)
      .catch((err) => {
        console.warn('Backend health check error:', err);
        setHealth({
          status: 'offline',
          version: '1.0.0',
          app_name: 'KuralAI',
          is_demo_mode: true,
          ai_provider: 'Local High-Fidelity Demo Engine',
        });
      });

    getCurrentUser()
      .then((user) => {
        if (user) {
          setCurrentUser(user);
          setView('dashboard');
          loadUserConversations();
        } else {
          setView('landing');
        }
      })
      .catch(() => {
        setView('landing');
      });
  }, []);

  const loadUserConversations = async () => {
    try {
      const list = await listConversations();
      setConversations(list);
    } catch (err) {
      console.warn('Failed to load conversations:', err);
    }
  };

  const handleSelectConversation = async (conversationId: string) => {
    try {
      setIsLoading(true);
      setActiveConversationId(conversationId);
      const detail = await getConversation(conversationId);

      // Convert stored MessageRecords into UI ConversationTurns
      const turns: ConversationTurn[] = detail.messages.map((m) => ({
        role: m.role,
        content: m.content,
        intent: m.intent,
        language: m.language,
        timestamp: m.created_at,
        audioText: m.audio_text,
        isDemoMode: m.is_demo_mode,
        everydayExample: m.everyday_example,
        steps: m.steps,
        codeOrFormula: m.code_or_formula,
        practiceQuestion: m.practice_question,
        followUpSuggestions: m.follow_up_suggestions || m.follow_ups,
      }));

      setMessages(turns);
    } catch (err) {
      console.error('Failed to open conversation:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewChat = () => {
    speechSynthesis.stop();
    speechRec.stopListening();
    speechRec.resetTranscript();
    setActiveConversationId(null);
    setMessages([]);
  };

  const handleRenameConversation = async (id: string, newTitle: string) => {
    try {
      const updated = await renameConversation(id, newTitle);
      setConversations((prev) =>
        prev.map((c) => (c.id === id ? { ...c, title: updated.title } : c))
      );
    } catch (err) {
      console.error('Failed to rename conversation:', err);
    }
  };

  const handleDeleteConversation = async (id: string) => {
    try {
      await deleteConversation(id);
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeConversationId === id) {
        handleNewChat();
      }
    } catch (err) {
      console.error('Failed to delete conversation:', err);
    }
  };

  const handleLogout = async () => {
    await logoutUser();
    setCurrentUser(null);
    setConversations([]);
    setActiveConversationId(null);
    setMessages([]);
    setView('landing');
  };

  const handleAuthSuccess = (user: User) => {
    setCurrentUser(user);
    setView('dashboard');
    loadUserConversations();
  };

  const handleSendMessage = useCallback(
    async (text: string) => {
      if (!text.trim() || isLoading) return;

      const userText = text.trim();
      const userTurn: ConversationTurn = {
        role: 'user',
        content: userText,
        language: targetLanguage,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, userTurn]);
      setIsLoading(true);

      try {
        let currentConvId = activeConversationId;

        // If authenticated and no active conversation, create one now
        if (currentUser && !currentConvId) {
          const newConv = await createConversation();
          currentConvId = newConv.id;
          setActiveConversationId(newConv.id);
          setConversations((prev) => [newConv, ...prev]);
        }

        let response;
        if (currentUser && currentConvId) {
          response = await sendConversationChat(currentConvId, userText, targetLanguage);
          // Refresh conversation list to get auto-generated title
          loadUserConversations();
        } else {
          // Guest mode fallback
          response = await sendChatMessage(userText, targetLanguage, messages, sessionId);
        }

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
    [isLoading, targetLanguage, messages, sessionId, speechSynthesis, currentUser, activeConversationId]
  );

  // If in landing page view:
  if (view === 'landing') {
    return (
      <>
        <LandingPage
          health={health}
          onGetStarted={() => {
            setAuthModalMode('register');
            setIsAuthModalOpen(true);
          }}
          onLogin={() => {
            setAuthModalMode('login');
            setIsAuthModalOpen(true);
          }}
          onTryGuest={() => {
            setView('dashboard');
          }}
        />

        <AuthModal
          isOpen={isAuthModalOpen}
          initialMode={authModalMode}
          onClose={() => setIsAuthModalOpen(false)}
          onSuccess={handleAuthSuccess}
        />
      </>
    );
  }

  // Dashboard Workspace View
  return (
    <div className="flex h-screen bg-zinc-50 font-sans overflow-hidden">
      {/* Collapsible Sidebar */}
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        currentUser={currentUser}
        isOpen={isSidebarOpen}
        onClose={() => setIsSidebarOpen(false)}
        onSelectConversation={handleSelectConversation}
        onNewChat={handleNewChat}
        onRenameConversation={handleRenameConversation}
        onDeleteConversation={handleDeleteConversation}
        onLogout={handleLogout}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        <Header
          health={health}
          currentUser={currentUser}
          onToggleSidebar={() => setIsSidebarOpen((prev) => !prev)}
          onNewChat={handleNewChat}
          onOpenAuth={() => {
            setAuthModalMode('login');
            setIsAuthModalOpen(true);
          }}
          onGoToLanding={() => setView('landing')}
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

      <AuthModal
        isOpen={isAuthModalOpen}
        initialMode={authModalMode}
        onClose={() => setIsAuthModalOpen(false)}
        onSuccess={handleAuthSuccess}
      />
    </div>
  );
};

export default App;
