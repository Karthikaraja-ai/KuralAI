import {
  AuthResponse,
  ChatResponse,
  ConversationDetail,
  ConversationSummary,
  ConversationTurn,
  HealthStatus,
  LanguageCode,
  User,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE || '';
const TOKEN_KEY = 'kuralai_jwt_token';

// ==========================================
// Token Helpers
// ==========================================

export function getStoredToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      localStorage.setItem(TOKEN_KEY, token);
    } else {
      localStorage.removeItem(TOKEN_KEY);
    }
  } catch {
    // Ignore localStorage errors (e.g. private browsing)
  }
}

function getAuthHeaders(): Record<string, string> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  const token = getStoredToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

// ==========================================
// Health & Diagnostic
// ==========================================

export async function checkHealth(): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.statusText}`);
  }
  return res.json();
}

// ==========================================
// Auth Services
// ==========================================

export async function registerUser(
  email: string,
  password: string,
  fullName: string
): Promise<AuthResponse> {
  const res = await fetch(`${API_BASE}/api/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email,
      password,
      full_name: fullName,
    }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Registration failed');
  }

  const data: AuthResponse = await res.json();
  setStoredToken(data.access_token);
  return data;
}

export async function loginUser(email: string, password: string): Promise<AuthResponse> {
  const res = await fetch(`${API_BASE}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Invalid email or password');
  }

  const data: AuthResponse = await res.json();
  setStoredToken(data.access_token);
  return data;
}

export async function getCurrentUser(): Promise<User | null> {
  const token = getStoredToken();
  if (!token) return null;

  try {
    const res = await fetch(`${API_BASE}/api/auth/me`, {
      method: 'GET',
      headers: getAuthHeaders(),
    });

    if (!res.ok) {
      if (res.status === 401) {
        setStoredToken(null);
      }
      return null;
    }

    return await res.json();
  } catch {
    return null;
  }
}

export async function logoutUser(): Promise<void> {
  try {
    await fetch(`${API_BASE}/api/auth/logout`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
  } catch {
    // Ignore network error on logout
  } finally {
    setStoredToken(null);
  }
}

// ==========================================
// Persistent Conversation Services
// ==========================================

export async function listConversations(query?: string): Promise<ConversationSummary[]> {
  const queryParam = query && query.trim() ? `?q=${encodeURIComponent(query.trim())}` : '';
  const res = await fetch(`${API_BASE}/api/conversations${queryParam}`, {
    method: 'GET',
    headers: getAuthHeaders(),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to fetch conversations');
  }

  return res.json();
}

export async function createConversation(title?: string): Promise<ConversationSummary> {
  const res = await fetch(`${API_BASE}/api/conversations`, {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify({ title: title || 'New Conversation' }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to create conversation');
  }

  return res.json();
}

export async function getConversation(conversationId: string): Promise<ConversationDetail> {
  const res = await fetch(`${API_BASE}/api/conversations/${encodeURIComponent(conversationId)}`, {
    method: 'GET',
    headers: getAuthHeaders(),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to load conversation details');
  }

  return res.json();
}

export async function renameConversation(
  conversationId: string,
  title: string
): Promise<ConversationSummary> {
  const res = await fetch(`${API_BASE}/api/conversations/${encodeURIComponent(conversationId)}`, {
    method: 'PATCH',
    headers: getAuthHeaders(),
    body: JSON.stringify({ title }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to rename conversation');
  }

  return res.json();
}

export async function deleteConversation(conversationId: string): Promise<{ success: boolean }> {
  const res = await fetch(`${API_BASE}/api/conversations/${encodeURIComponent(conversationId)}`, {
    method: 'DELETE',
    headers: getAuthHeaders(),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to delete conversation');
  }

  return res.json();
}

export async function sendConversationChat(
  conversationId: string,
  message: string,
  targetLanguage: LanguageCode = 'auto'
): Promise<ChatResponse> {
  const res = await fetch(
    `${API_BASE}/api/conversations/${encodeURIComponent(conversationId)}/chat`,
    {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        message,
        target_language: targetLanguage,
      }),
    }
  );

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errorData.detail || 'Failed to send message');
  }

  return res.json();
}

// ==========================================
// Standalone / Guest Chat Service
// ==========================================

export async function sendChatMessage(
  message: string,
  targetLanguage: LanguageCode,
  history: ConversationTurn[],
  sessionId: string = 'default-session'
): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: getAuthHeaders(),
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
