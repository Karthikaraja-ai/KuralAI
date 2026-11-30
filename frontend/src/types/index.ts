export type LanguageCode = 'auto' | 'en' | 'ta' | 'tanglish';

export type IntentType = 'tutor' | 'translate' | 'general' | 'follow_up';

export interface User {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ConversationTurn {
  role: 'user' | 'assistant';
  content: string;
  intent?: IntentType;
  language?: string;
  timestamp?: string;
  audioText?: string;
  isDemoMode?: boolean;
  everydayExample?: string;
  steps?: string[];
  codeOrFormula?: string;
  practiceQuestion?: string;
  followUpSuggestions?: string[];
}

export interface ChatResponse {
  reply: string;
  audio_text: string;
  intent: IntentType;
  detected_language: string;
  response_language: string;
  is_demo_mode: boolean;
  everyday_example?: string;
  steps?: string[];
  code_or_formula?: string;
  practice_question?: string;
  follow_up_suggestions: string[];
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface MessageRecord {
  id: string | number;
  conversation_id: string;
  role: 'user' | 'assistant';
  content: string;
  intent?: IntentType;
  language?: string;
  audio_text?: string;
  is_demo_mode?: boolean;
  everyday_example?: string;
  steps?: string[];
  code_or_formula?: string;
  practice_question?: string;
  follow_ups?: string[];
  follow_up_suggestions?: string[];
  created_at: string;
}

export interface ConversationDetail {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: MessageRecord[];
}

export interface HealthStatus {
  status: string;
  version: string;
  app_name: string;
  is_demo_mode: boolean;
  ai_provider: string;
}
