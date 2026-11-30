import React from 'react';
import { Volume2, Sparkles, Menu, LogIn, Plus } from 'lucide-react';
import { HealthStatus, User } from '../types';

interface HeaderProps {
  health: HealthStatus | null;
  currentUser: User | null;
  onToggleSidebar: () => void;
  onNewChat: () => void;
  onOpenAuth: () => void;
  onGoToLanding: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  health,
  currentUser,
  onToggleSidebar,
  onNewChat,
  onOpenAuth,
  onGoToLanding,
}) => {
  return (
    <header className="border-b border-zinc-200 bg-white/80 backdrop-blur-sm sticky top-0 z-20">
      <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onToggleSidebar}
            aria-label="Toggle sidebar"
            className="p-1.5 -ml-1 text-zinc-600 hover:text-zinc-900 hover:bg-zinc-100 rounded-md transition-colors"
          >
            <Menu className="w-5 h-5" strokeWidth={1.5} />
          </button>

          <button
            type="button"
            onClick={onGoToLanding}
            className="flex items-center gap-2.5 text-left focus:outline-none"
          >
            <div className="w-8 h-8 rounded-lg bg-zinc-900 flex items-center justify-center text-emerald-400 shadow-2xs">
              <Volume2 className="w-4 h-4" strokeWidth={1.75} />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-zinc-900 tracking-tight text-sm">KuralAI</span>
                {health?.is_demo_mode ? (
                  <span className="inline-flex items-center px-1.5 py-0.2 rounded text-[10px] font-medium bg-amber-50 text-amber-700 border border-amber-200/60">
                    Demo mode
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 px-1.5 py-0.2 rounded text-[10px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200/60">
                    <Sparkles className="w-2.5 h-2.5" />
                    {health?.ai_provider || 'Live AI'}
                  </span>
                )}
              </div>
            </div>
          </button>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onNewChat}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-zinc-700 hover:text-zinc-900 hover:bg-zinc-100 rounded-md transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">New Chat</span>
          </button>

          {!currentUser ? (
            <button
              type="button"
              onClick={onOpenAuth}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-zinc-900 hover:bg-zinc-800 rounded-md shadow-2xs transition-colors"
            >
              <LogIn className="w-3.5 h-3.5" />
              <span>Sign In</span>
            </button>
          ) : (
            <div className="flex items-center gap-2 pl-1 border-l border-zinc-200 text-xs text-zinc-600">
              <span className="hidden sm:inline font-medium text-zinc-800 truncate max-w-[120px]">
                {currentUser.full_name}
              </span>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
