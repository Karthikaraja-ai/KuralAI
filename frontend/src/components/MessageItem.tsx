import React from 'react';
import { Volume2, VolumeX, Copy, Check, Sparkles, Terminal, HelpCircle } from 'lucide-react';
import { ConversationTurn } from '../types';
import { ModeBadge } from './ModeBadge';

interface MessageItemProps {
  turn: ConversationTurn;
  index: number;
  isSpeaking: boolean;
  onSpeak: (text: string, language?: string, turnId?: string) => void;
  onStopSpeak: () => void;
  onSelectSuggestion?: (prompt: string) => void;
}

export const MessageItem: React.FC<MessageItemProps> = ({
  turn,
  index,
  isSpeaking,
  onSpeak,
  onStopSpeak,
  onSelectSuggestion,
}) => {
  const [copied, setCopied] = React.useState(false);
  const turnId = `turn-${index}`;

  const handleCopy = () => {
    navigator.clipboard.writeText(turn.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (turn.role === 'user') {
    return (
      <div className="flex justify-end my-3">
        <div className="max-w-[85%] sm:max-w-[75%] rounded-2xl rounded-tr-xs bg-zinc-900 text-zinc-100 px-4 py-3 text-sm leading-relaxed shadow-xs">
          <p className="whitespace-pre-wrap">{turn.content}</p>
        </div>
      </div>
    );
  }

  // Assistant turn
  const audioTextToRead = turn.audioText || turn.content;

  return (
    <div className="flex gap-3 my-4">
      <div className="w-8 h-8 rounded-full bg-zinc-900 text-emerald-400 flex items-center justify-center shrink-0 mt-0.5 shadow-xs">
        <span className="font-semibold text-xs tracking-tight">K</span>
      </div>

      <div className="flex-1 min-w-0 bg-white border border-zinc-200/90 rounded-2xl rounded-tl-xs p-4 shadow-xs">
        {/* Header bar */}
        <div className="flex items-center justify-between border-b border-zinc-100 pb-2.5 mb-3">
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-zinc-900">Kural</span>
            <ModeBadge intent={turn.intent} language={turn.language} isDemoMode={turn.isDemoMode} />
          </div>

          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={handleCopy}
              aria-label="Copy response"
              className="p-1.5 text-zinc-400 hover:text-zinc-700 hover:bg-zinc-100 rounded-md transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
              title="Copy text"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
            </button>

            <button
              type="button"
              onClick={() => {
                if (isSpeaking) {
                  onStopSpeak();
                } else {
                  onSpeak(audioTextToRead, turn.language, turnId);
                }
              }}
              aria-label={isSpeaking ? 'Stop speaking' : 'Read aloud'}
              className={`p-1.5 rounded-md transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400 ${
                isSpeaking
                  ? 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100'
                  : 'text-zinc-400 hover:text-zinc-700 hover:bg-zinc-100'
              }`}
              title={isSpeaking ? 'Stop speaking' : 'Listen to response'}
            >
              {isSpeaking ? (
                <VolumeX className="w-3.5 h-3.5 animate-pulse" />
              ) : (
                <Volume2 className="w-3.5 h-3.5" />
              )}
            </button>
          </div>
        </div>

        {/* Primary Content */}
        <div className="text-sm text-zinc-800 leading-relaxed space-y-3 prose-sm max-w-none">
          <div className="whitespace-pre-wrap">{turn.content}</div>
        </div>

        {/* Code / Formula block if provided separately */}
        {turn.codeOrFormula && (
          <div className="mt-3 rounded-lg bg-zinc-900 text-zinc-100 p-3 text-xs font-mono overflow-x-auto border border-zinc-800">
            <div className="flex items-center gap-1.5 text-zinc-400 mb-1.5 border-b border-zinc-800 pb-1">
              <Terminal className="w-3.5 h-3.5" />
              <span>Logic / Code snippet</span>
            </div>
            <pre><code>{turn.codeOrFormula}</code></pre>
          </div>
        )}

        {/* Follow-up suggestions */}
        {turn.followUpSuggestions && turn.followUpSuggestions.length > 0 && onSelectSuggestion && (
          <div className="mt-4 pt-3 border-t border-zinc-100">
            <div className="flex items-center gap-1 text-[11px] font-medium text-zinc-500 mb-2">
              <Sparkles className="w-3 h-3 text-amber-500" />
              <span>Suggested follow-ups:</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {turn.followUpSuggestions.map((suggestion, sIdx) => (
                <button
                  key={sIdx}
                  type="button"
                  onClick={() => onSelectSuggestion(suggestion)}
                  className="text-xs px-2.5 py-1 bg-zinc-50 hover:bg-zinc-100 text-zinc-700 border border-zinc-200/80 rounded-md transition-colors text-left focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
