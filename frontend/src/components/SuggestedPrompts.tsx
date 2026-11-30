import React from 'react';
import { BookOpen, Languages, Sparkles } from 'lucide-react';

interface SuggestedPromptsProps {
  onSelect: (prompt: string) => void;
}

interface PromptCard {
  category: 'Tutor' | 'Translate';
  title: string;
  prompt: string;
  language: string;
  icon: 'tutor' | 'translate';
}

const STARTER_PROMPTS: PromptCard[] = [
  {
    category: 'Tutor',
    title: 'Concept Breakdown (English)',
    prompt: 'Explain artificial intelligence in simple words.',
    language: 'English',
    icon: 'tutor',
  },
  {
    category: 'Tutor',
    title: 'நிரலாக்கம் விளக்கம் (Tamil)',
    prompt: 'செயற்கை நுண்ணறிவு என்றால் என்ன?',
    language: 'Tamil',
    icon: 'tutor',
  },
  {
    category: 'Tutor',
    title: 'Python Functions (Tanglish)',
    prompt: 'Python la function na enna?',
    language: 'Tanglish',
    icon: 'tutor',
  },
  {
    category: 'Translate',
    title: 'English to Tamil Translation',
    prompt: "Translate 'Knowledge is power' into Tamil.",
    language: 'Tamil',
    icon: 'translate',
  },
  {
    category: 'Tutor',
    title: 'Data Structures (Tanglish)',
    prompt: 'Array and Data Structure simple ah explain pannu.',
    language: 'Tanglish',
    icon: 'tutor',
  },
  {
    category: 'Translate',
    title: 'Sentence to English',
    prompt: 'Indha English paragraph ah simple Tanglish la explain pannu.',
    language: 'Tanglish',
    icon: 'translate',
  },
];

export const SuggestedPrompts: React.FC<SuggestedPromptsProps> = ({ onSelect }) => {
  return (
    <div className="py-6">
      <div className="flex items-center gap-1.5 text-xs font-medium text-zinc-500 mb-3 px-1">
        <Sparkles className="w-3.5 h-3.5 text-amber-500" strokeWidth={1.5} />
        <span>Try asking Kural:</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
        {STARTER_PROMPTS.map((item, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => onSelect(item.prompt)}
            className="flex flex-col items-start p-3 bg-white hover:bg-zinc-50/80 border border-zinc-200/90 hover:border-zinc-300 rounded-xl transition-all text-left group shadow-xs focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
          >
            <div className="flex items-center justify-between w-full mb-1.5">
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-zinc-500">
                {item.icon === 'tutor' ? (
                  <BookOpen className="w-3 h-3 text-emerald-600" strokeWidth={1.5} />
                ) : (
                  <Languages className="w-3 h-3 text-sky-600" strokeWidth={1.5} />
                )}
                {item.category}
              </span>
              <span className="text-[10px] uppercase tracking-wider font-medium text-zinc-400 bg-zinc-100 px-1.5 py-0.5 rounded">
                {item.language}
              </span>
            </div>
            <p className="text-xs text-zinc-800 font-medium group-hover:text-zinc-900 line-clamp-2">
              "{item.prompt}"
            </p>
          </button>
        ))}
      </div>
    </div>
  );
};
