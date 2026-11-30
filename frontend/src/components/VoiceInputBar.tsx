import React, { useState, useEffect, useRef } from 'react';
import { Mic, MicOff, Send, Check, X, AlertCircle, Loader2 } from 'lucide-react';
import { LanguageCode } from '../types';

interface VoiceInputBarProps {
  isListening: boolean;
  transcript: string;
  interimTranscript: string;
  isSupported: boolean;
  error: string | null;
  isLoading: boolean;
  targetLanguage: LanguageCode;
  onStartListening: () => void;
  onStopListening: () => void;
  onResetTranscript: () => void;
  onSubmit: (text: string) => void;
}

export const VoiceInputBar: React.FC<VoiceInputBarProps> = ({
  isListening,
  transcript,
  interimTranscript,
  isSupported,
  error,
  isLoading,
  targetLanguage,
  onStartListening,
  onStopListening,
  onResetTranscript,
  onSubmit,
}) => {
  const [textInput, setTextInput] = useState('');
  const [isEditingTranscript, setIsEditingTranscript] = useState(false);
  const [editableTranscript, setEditableTranscript] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

  // Sync speech transcript into editable state
  useEffect(() => {
    if (transcript) {
      setEditableTranscript(transcript);
    }
  }, [transcript]);

  const handleSendText = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const message = textInput.trim();
    if (!message || isLoading) return;
    onSubmit(message);
    setTextInput('');
  };

  const handleConfirmTranscript = () => {
    const message = editableTranscript.trim();
    if (!message || isLoading) return;
    onStopListening();
    onSubmit(message);
    onResetTranscript();
    setEditableTranscript('');
    setIsEditingTranscript(false);
  };

  const handleCancelTranscript = () => {
    onStopListening();
    onResetTranscript();
    setEditableTranscript('');
    setIsEditingTranscript(false);
  };

  const hasRecognizedSpeech = Boolean(transcript || interimTranscript);

  return (
    <div className="border-t border-zinc-200 bg-white/95 backdrop-blur-sm p-4 sticky bottom-0 z-20">
      <div className="max-w-4xl mx-auto space-y-3">
        {/* Error notification */}
        {error && (
          <div className="flex items-center gap-2 p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-amber-800 text-xs">
            <AlertCircle className="w-4 h-4 shrink-0 text-amber-600" />
            <span className="flex-1">{error}</span>
          </div>
        )}

        {/* Live speech preview & confirmation box */}
        {(hasRecognizedSpeech || isListening) && (
          <div className="p-3 bg-zinc-50 border border-zinc-300 rounded-xl space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="relative flex h-2.5 w-2.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
                </span>
                <span className="text-xs font-medium text-zinc-700">
                  {isListening ? 'Listening to your voice...' : 'Speech recognized (Review or edit before sending)'}
                </span>
              </div>
              <span className="text-[11px] text-zinc-400 font-mono">
                {targetLanguage === 'ta' ? 'ta-IN' : 'en-IN'}
              </span>
            </div>

            {/* Editable or live text */}
            <div className="relative">
              <input
                type="text"
                value={editableTranscript || interimTranscript}
                onChange={(e) => {
                  setEditableTranscript(e.target.value);
                  setIsEditingTranscript(true);
                }}
                placeholder="Spoken words will appear here..."
                className="w-full text-sm font-medium bg-white text-zinc-900 border border-zinc-200 rounded-lg px-3 py-2 pr-20 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
              />

              <div className="absolute right-1.5 top-1.5 flex items-center gap-1">
                <button
                  type="button"
                  onClick={handleConfirmTranscript}
                  disabled={!editableTranscript.trim() || isLoading}
                  aria-label="Confirm and send spoken query"
                  className="p-1 rounded bg-zinc-900 text-white hover:bg-zinc-800 disabled:opacity-40 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
                  title="Confirm & Send"
                >
                  <Check className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  onClick={handleCancelTranscript}
                  aria-label="Cancel speech input"
                  className="p-1 rounded text-zinc-400 hover:text-zinc-600 hover:bg-zinc-100 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
                  title="Discard"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Main Input Dock */}
        <div className="flex items-center gap-2">
          {/* Prominent Voice Mic Button */}
          <button
            type="button"
            onClick={() => {
              if (isListening) {
                onStopListening();
              } else {
                onStartListening();
              }
            }}
            aria-label={isListening ? 'Stop recording voice' : 'Start speaking to Kural'}
            className={`relative flex items-center justify-center w-11 h-11 rounded-full transition-all shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 ${
              isListening
                ? 'bg-rose-600 text-white shadow-md ring-rose-400 ring-4 ring-opacity-40'
                : 'bg-zinc-900 text-zinc-100 hover:bg-zinc-800 shadow-sm focus-visible:ring-zinc-900'
            } ${!isSupported ? 'opacity-60 cursor-not-allowed' : ''}`}
            title={isListening ? 'Stop recording' : 'Speak to Kural'}
          >
            {isListening ? (
              <MicOff className="w-5 h-5 animate-pulse" />
            ) : (
              <Mic className="w-5 h-5 text-emerald-400" />
            )}
          </button>

          {/* Text Input Fallback / Hybrid Input */}
          <form onSubmit={handleSendText} className="flex-1 flex items-center gap-2">
            <div className="relative flex-1">
              <input
                ref={inputRef}
                type="text"
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder="Type your question or translation in English, Tamil or Tanglish..."
                disabled={isLoading}
                className="w-full text-sm bg-zinc-50 hover:bg-zinc-100/70 focus:bg-white text-zinc-900 border border-zinc-200 rounded-xl px-4 py-2.5 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400 disabled:opacity-50"
              />
            </div>

            <button
              type="submit"
              disabled={!textInput.trim() || isLoading}
              aria-label="Send message"
              className="flex items-center justify-center w-11 h-11 rounded-xl bg-zinc-900 hover:bg-zinc-800 text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors shrink-0 shadow-xs focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-400"
            >
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin text-zinc-400" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
