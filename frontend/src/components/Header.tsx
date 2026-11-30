import React from 'react';
import { Volume2, RotateCcw, Sparkles } from 'lucide-react';
import { HealthStatus } from '../types';

interface HeaderProps {
  health: HealthStatus | null;
  onClearSession: () => void;
  hasMessages: boolean;
}

export const Header: React.FC<HeaderProps> = ({ health, onClearSession, hasMessages }) => {
  return (
    <header className="border-b border-zinc-200 bg-white/80 backdrop-blur-sm sticky top-0 z-20">
      <div className="max-w-4xl mx-auto px-4 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-zinc-900 flex items-center justify-center text-emerald-400 shadow-sm">
            <Volume2 className="w-5 h-5" strokeWidth={1.75} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-semibold text-zinc-900 tracking-tight text-base">KuralAI</span>
              {health?.is_demo_mode ? (
                <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-amber-50 text-amber-700 border border-amber-200/60">
                  Demo mode
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200/60">
                  <Sparkles className="w-3 h-3" />
                  {health?.ai_provider || 'Live AI'}
                </span>
              )}
            </div>
            <p className="text-xs text-zinc-500 font-normal">
              Your voice. Your language. Your learning companion.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {hasMessages && (
            <button
              type="button"
              onClick={onClearSession}
              aria-label="Clear conversation"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-zinc-600 hover:text-zinc-900 hover:bg-zinc-100 rounded-md transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-zinc-400"
            >
              <RotateCcw className="w-3.5 h-3.5" strokeWidth={1.5} />
              <span>New chat</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
};
