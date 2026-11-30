import { useState, useEffect, useCallback, useRef } from 'react';

interface SpeechSynthesisHook {
  isSupported: boolean;
  isSpeaking: boolean;
  currentSpeakingId: string | null;
  speak: (text: string, language?: string, turnId?: string) => void;
  pause: () => void;
  resume: () => void;
  stop: () => void;
}

export function useSpeechSynthesis(): SpeechSynthesisHook {
  const [isSupported, setIsSupported] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [currentSpeakingId, setCurrentSpeakingId] = useState<string | null>(null);
  const voicesRef = useRef<SpeechSynthesisVoice[]>([]);

  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      setIsSupported(true);

      const updateVoices = () => {
        voicesRef.current = window.speechSynthesis.getVoices();
      };

      updateVoices();
      window.speechSynthesis.onvoiceschanged = updateVoices;
    }
  }, []);

  const stop = useCallback(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      setCurrentSpeakingId(null);
    }
  }, []);

  const pause = useCallback(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.pause();
      setIsSpeaking(false);
    }
  }, []);

  const resume = useCallback(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.resume();
      setIsSpeaking(true);
    }
  }, []);

  const speak = useCallback(
    (text: string, language: string = 'en', turnId: string = 'default') => {
      if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
        return;
      }

      // Stop any active utterance first
      window.speechSynthesis.cancel();

      if (!text || !text.trim()) {
        return;
      }

      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.pitch = 1.0;

      // Select voice based on language
      const voices = voicesRef.current.length > 0 ? voicesRef.current : window.speechSynthesis.getVoices();
      
      let selectedVoice: SpeechSynthesisVoice | undefined;
      if (language === 'ta') {
        selectedVoice = voices.find((v) => v.lang.startsWith('ta'));
      } else {
        // Prefer Indian English voice if available, else standard English
        selectedVoice = voices.find((v) => v.lang === 'en-IN') || voices.find((v) => v.lang.startsWith('en'));
      }

      if (selectedVoice) {
        utterance.voice = selectedVoice;
        utterance.lang = selectedVoice.lang;
      } else {
        utterance.lang = language === 'ta' ? 'ta-IN' : 'en-IN';
      }

      utterance.onstart = () => {
        setIsSpeaking(true);
        setCurrentSpeakingId(turnId);
      };

      utterance.onend = () => {
        setIsSpeaking(false);
        setCurrentSpeakingId(null);
      };

      utterance.onerror = () => {
        setIsSpeaking(false);
        setCurrentSpeakingId(null);
      };

      window.speechSynthesis.speak(utterance);
    },
    []
  );

  return {
    isSupported,
    isSpeaking,
    currentSpeakingId,
    speak,
    pause,
    resume,
    stop,
  };
}
