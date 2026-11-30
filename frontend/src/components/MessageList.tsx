import React, { useEffect, useRef } from 'react';
import { Volume2, BookOpen, Languages, Sparkles, Loader2 } from 'lucide-react';
import { ConversationTurn } from '../types';
import { MessageItem } from './MessageItem';
import { SuggestedPrompts } from './SuggestedPrompts';

interface MessageListProps {
  messages: ConversationTurn[];
  isLoading: boolean;
  isSpeaking: boolean;
  currentSpeakingId: string | null;
  onSpeak: (text: string, language?: string, turnId?: string) => void;
  onStopSpeak: () => void;
  onSelectPrompt: (prompt: string) => void;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isLoading,
  isSpeaking,
  currentSpeakingId,
  onSpeak,
  onStopSpeak,
  onSelectPrompt,
}) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  if (messages.length === 0) {
    return (
      <div className="flex-1 flex flex-col justify-center max-w-4xl mx-auto w-full px-4 py-8">
        {/* Welcome Card */}
        <div className="p-6 rounded-2xl bg-white border border-zinc-200/90 shadow-xs space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-zinc-900 text-emerald-400 flex items-center justify-center shadow-xs">
              <Volume2 className="w-5 h-5" strokeWidth={1.75} />
            </div>
            <div>
              <h2 className="text-base font-semibold text-zinc-900">Vanakkam! I'm Kural.</h2>
              <p className="text-xs text-zinc-500">Your AI learning and language companion</p>
            </div>
          </div>

          <p className="text-sm text-zinc-700 leading-relaxed">
            "Vanakkam! I'm Kural, your learning and language companion. Ask me anything, clear your doubts or translate something. You can speak or write in <strong className="font-medium text-zinc-900">Tamil</strong>, <strong className="font-medium text-zinc-900">English</strong> or <strong className="font-medium text-zinc-900">Tanglish</strong>. Let's learn together!"
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
            <div className="p-3 rounded-xl bg-zinc-50 border border-zinc-200/70 space-y-1">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-zinc-900">
                <BookOpen className="w-3.5 h-3.5 text-emerald-600" />
                <span>AI academic tutor</span>
              </div>
              <p className="text-xs text-zinc-600 leading-normal">
                Explains Math, CS, Programming, and AI step-by-step with simple analogies.
              </p>
            </div>

            <div className="p-3 rounded-xl bg-zinc-50 border border-zinc-200/70 space-y-1">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-zinc-900">
                <Languages className="w-3.5 h-3.5 text-sky-600" />
                <span>Multilingual translator</span>
              </div>
              <p className="text-xs text-zinc-600 leading-normal">
                Translates sentences and technical content between English, Tamil, and Tanglish.
              </p>
            </div>
          </div>
        </div>

        {/* Suggested Starter Prompts */}
        <SuggestedPrompts onSelect={onSelectPrompt} />
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto max-w-4xl mx-auto w-full px-4 py-4 space-y-2">
      {messages.map((turn, index) => {
        const turnId = `turn-${index}`;
        const isThisSpeaking = isSpeaking && currentSpeakingId === turnId;
        return (
          <MessageItem
            key={index}
            turn={turn}
            index={index}
            isSpeaking={isThisSpeaking}
            onSpeak={onSpeak}
            onStopSpeak={onStopSpeak}
            onSelectSuggestion={onSelectPrompt}
          />
        );
      })}

      {/* Loading turn indicator */}
      {isLoading && (
        <div className="flex gap-3 my-4">
          <div className="w-8 h-8 rounded-full bg-zinc-900 text-emerald-400 flex items-center justify-center shrink-0 shadow-xs">
            <span className="font-semibold text-xs">K</span>
          </div>
          <div className="bg-white border border-zinc-200 rounded-2xl rounded-tl-xs px-4 py-3 shadow-xs flex items-center gap-2 text-xs text-zinc-500 font-medium">
            <Loader2 className="w-3.5 h-3.5 animate-spin text-zinc-400" />
            <span>Kural is thinking and structuring explanation...</span>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
};
