import { ChatResponse, ConversationTurn, HealthStatus, LanguageCode } from '../types';

const API_BASE = import.meta.env.VITE_API_BASE || '';

export async function checkHealth(): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.statusText}`);
  }
  return res.json();
}

export async function sendChatMessage(
  message: string,
  targetLanguage: LanguageCode,
  history: ConversationTurn[],
  sessionId: string = 'default-session'
): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message,
      target_language: targetLanguage,
      session_id: sessionId,
      conversation_history: history.map((t) => ({
        role: t.role,
        content: t.content,
        intent: t.intent,
        language: t.language,
      })),
    }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to process message');
  }

  return res.json();
}
