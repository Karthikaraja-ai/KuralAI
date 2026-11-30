import React from 'react';
import { BookOpen, Languages, Sparkles, MessageCircle } from 'lucide-react';
import { IntentType } from '../types';

interface ModeBadgeProps {
  intent?: IntentType;
  language?: string;
  isDemoMode?: boolean;
}

export const ModeBadge: React.FC<ModeBadgeProps> = ({ intent, language, isDemoMode }) => {
  if (!intent) return null;

  const getBadgeConfig = () => {
    switch (intent) {
      case 'tutor':
        return {
          icon: <BookOpen className="w-3 h-3 text-emerald-600" strokeWidth={1.5} />,
          label: 'AI tutor',
          style: 'bg-emerald-50 text-emerald-800 border-emerald-200/60',
        };
      case 'translate':
        return {
          icon: <Languages className="w-3 h-3 text-sky-600" strokeWidth={1.5} />,
          label: 'AI translator',
          style: 'bg-sky-50 text-sky-800 border-sky-200/60',
        };
      case 'follow_up':
        return {
          icon: <Sparkles className="w-3 h-3 text-amber-600" strokeWidth={1.5} />,
          label: 'Follow-up',
          style: 'bg-amber-50 text-amber-800 border-amber-200/60',
        };
      default:
        return {
          icon: <MessageCircle className="w-3 h-3 text-zinc-500" strokeWidth={1.5} />,
          label: 'Assistant',
          style: 'bg-zinc-100 text-zinc-700 border-zinc-200',
        };
    }
  };

  const config = getBadgeConfig();

  return (
    <div className="flex items-center gap-1.5">
      <span
        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-medium border ${config.style}`}
      >
        {config.icon}
        <span>{config.label}</span>
      </span>
      {language && (
        <span className="text-[11px] text-zinc-400 font-medium uppercase tracking-wider">
          {language}
        </span>
      )}
      {isDemoMode !== undefined && (
        <span
          className={`text-[10px] px-1.5 py-0.2 rounded font-medium ${
            isDemoMode
              ? 'bg-amber-50 text-amber-700 border border-amber-200/60'
              : 'bg-emerald-50 text-emerald-700 border border-emerald-200/60'
          }`}
        >
          {isDemoMode ? 'Demo' : 'Live AI'}
        </span>
      )}
    </div>
  );
};
