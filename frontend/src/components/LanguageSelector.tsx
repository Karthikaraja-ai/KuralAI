import React from 'react';
import { Languages } from 'lucide-react';
import { LanguageCode } from '../types';

interface LanguageSelectorProps {
  selected: LanguageCode;
  onChange: (lang: LanguageCode) => void;
}

const LANGUAGES: { code: LanguageCode; label: string; subLabel: string }[] = [
  { code: 'auto', label: 'Auto detect', subLabel: 'Natural' },
  { code: 'en', label: 'English', subLabel: 'Clear terminology' },
  { code: 'ta', label: 'Tamil', subLabel: 'தமிழ்' },
  { code: 'tanglish', label: 'Tanglish', subLabel: 'Mixed Tamil-English' },
];

export const LanguageSelector: React.FC<LanguageSelectorProps> = ({ selected, onChange }) => {
  return (
    <div className="flex items-center justify-between py-2 px-3 bg-zinc-100/70 border border-zinc-200/80 rounded-lg text-xs">
      <div className="flex items-center gap-1.5 text-zinc-600 font-medium shrink-0">
        <Languages className="w-4 h-4 text-zinc-500" strokeWidth={1.5} />
        <span>Response language:</span>
      </div>

      <div className="flex items-center gap-1 overflow-x-auto py-0.5" role="radiogroup" aria-label="Response language">
        {LANGUAGES.map((lang) => {
          const isActive = selected === lang.code;
          return (
            <button
              key={lang.code}
              type="button"
              role="radio"
              aria-checked={isActive}
              onClick={() => onChange(lang.code)}
              className={`px-2.5 py-1 rounded-md font-medium transition-colors text-xs whitespace-nowrap focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400 ${
                isActive
                  ? 'bg-zinc-900 text-white shadow-xs'
                  : 'text-zinc-600 hover:text-zinc-900 hover:bg-zinc-200/60'
              }`}
            >
              {lang.label}
            </button>
          );
        })}
      </div>
    </div>
  );
};
