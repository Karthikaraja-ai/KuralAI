import React, { useState } from 'react';
import {
  Volume2,
  ArrowRight,
  Sparkles,
  BookOpen,
  Languages,
  Mic,
  History,
  CheckCircle2,
  GraduationCap,
} from 'lucide-react';
import { HealthStatus } from '../types';

interface LandingPageProps {
  health: HealthStatus | null;
  onGetStarted: () => void;
  onLogin: () => void;
  onTryGuest: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  health,
  onGetStarted,
  onLogin,
  onTryGuest,
}) => {
  const [activeTab, setActiveTab] = useState<'tanglish' | 'tamil' | 'english'>('tanglish');

  const languageDemos = {
    tanglish: {
      userQuestion: 'Recursion concept puriyala, real-world example oda Tanglish la explain pannu?',
      kuralTitle: 'Recursion Explanation in Simple Tanglish',
      kuralReply:
        'Recursion na oru function thanaye thirumba call pannikiradhu. Russian nesting dolls (Matryoshka) maadhiri yosichu paarunga — periya doll kulla chinna doll irukkum, kadaisiya base doll vara varaikkum open pannuvom.',
      points: [
        'Base Case: Stop pandra condition (dolls stop reaching zero).',
        'Recursive Call: Function calling itself with smaller input.',
      ],
      badge: 'Tanglish AI Tutor',
    },
    tamil: {
      userQuestion: 'இயந்திரக் கற்றல் (Machine Learning) என்றால் என்ன? எளிமையாக விளக்குங்கள்.',
      kuralTitle: 'எளிய தமிழ் விளக்கம்',
      kuralReply:
        'இயந்திரக் கற்றல் என்பது கணினிகள் மனிதர்களைப் போல அனுபவத்திலிருந்து சுயமாகக் கற்றுக்கொள்ள உதவும் ஒரு செயற்கை நுண்ணறிவுத் தொழில்நுட்பம் ஆகும்.',
      points: [
        'தரவுகள் (Data) மூலம் வடிவங்களைக் கண்டறிதல்.',
        'மனித தலையீடு இன்றி தானாக முடிவெடுக்கும் திறன்.',
      ],
      badge: 'தமிழ் பயிற்றுநர்',
    },
    english: {
      userQuestion: 'Explain Big O Notation with a student-friendly analogy.',
      kuralTitle: 'Algorithmic Complexity in Plain English',
      kuralReply:
        'Big O notation measures how the runtime or memory requirements of an algorithm scale as the input size grows. Imagine finding a contact in a phonebook of 10 people versus 10 million people.',
      points: [
        'O(1): Constant time (looking up the first page).',
        'O(log n): Binary search (dividing pages in half each step).',
      ],
      badge: 'English Technical Tutor',
    },
  };

  const currentDemo = languageDemos[activeTab];

  return (
    <div className="min-h-screen bg-zinc-50 text-zinc-900 flex flex-col font-sans selection:bg-emerald-100 selection:text-emerald-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-zinc-200/80 bg-white/85 backdrop-blur-md">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-zinc-900 flex items-center justify-center text-emerald-400 shadow-sm">
              <Volume2 className="w-5 h-5" strokeWidth={1.75} />
            </div>
            <div className="flex items-center gap-2">
              <span className="font-semibold text-zinc-900 text-lg tracking-tight">KuralAI</span>
              {health?.is_demo_mode ? (
                <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-amber-50 text-amber-700 border border-amber-200/70">
                  Demo ready
                </span>
              ) : (
                <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200/70 inline-flex items-center gap-1">
                  <Sparkles className="w-2.5 h-2.5" />
                  {health?.ai_provider || 'Live AI'}
                </span>
              )}
            </div>
          </div>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-zinc-600">
            <a href="#features" className="hover:text-zinc-900 transition-colors">
              Features
            </a>
            <a href="#languages" className="hover:text-zinc-900 transition-colors">
              Languages
            </a>
            <a href="#how-it-works" className="hover:text-zinc-900 transition-colors">
              How it Works
            </a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={onLogin}
              className="px-3.5 py-1.5 text-sm font-medium text-zinc-700 hover:text-zinc-900 hover:bg-zinc-100 rounded-md transition-colors"
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={onGetStarted}
              className="px-4 py-1.5 text-sm font-medium text-white bg-zinc-900 hover:bg-zinc-800 rounded-md shadow-sm transition-colors inline-flex items-center gap-1.5"
            >
              <span>Get Started</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative pt-16 pb-20 px-4 max-w-5xl mx-auto text-center flex flex-col items-center">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-zinc-100 border border-zinc-200/80 text-xs font-medium text-zinc-700 mb-6">
          <GraduationCap className="w-3.5 h-3.5 text-emerald-600" />
          <span>Designed for Indian Engineering & College Students</span>
        </div>

        <h1 className="text-4xl sm:text-5xl md:text-6xl font-semibold tracking-tight text-zinc-900 max-w-3xl leading-[1.15]">
          Your Learning Companion.{' '}
          <span className="text-zinc-500 font-normal">Your Language. Your World.</span>
        </h1>

        <p className="mt-5 text-base sm:text-lg text-zinc-600 max-w-2xl leading-relaxed">
          Kural bridges the language barrier for Indian students. Speak naturally, ask academic
          doubts, and learn complex technical concepts through tailored explanations in{' '}
          <strong className="text-zinc-900 font-medium">English</strong>,{' '}
          <strong className="text-zinc-900 font-medium">Tamil</strong>, and{' '}
          <strong className="text-zinc-900 font-medium">Tanglish</strong>.
        </p>

        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <button
            type="button"
            onClick={onGetStarted}
            className="px-5 py-2.5 text-sm font-medium text-white bg-zinc-900 hover:bg-zinc-800 rounded-lg shadow-sm transition-colors inline-flex items-center gap-2"
          >
            <span>Start Free Study Session</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={onTryGuest}
            className="px-4 py-2.5 text-sm font-medium text-zinc-700 bg-white border border-zinc-200 hover:bg-zinc-50 rounded-lg shadow-2xs transition-colors inline-flex items-center gap-2"
          >
            <Mic className="w-4 h-4 text-emerald-600" />
            <span>Try Voice Assistant Demo</span>
          </button>
        </div>

        {/* Feature Pills */}
        <div className="mt-10 grid grid-cols-2 sm:grid-cols-4 gap-3 text-left w-full max-w-3xl">
          <div className="p-3 bg-white rounded-lg border border-zinc-200/80 shadow-2xs flex items-center gap-2.5">
            <BookOpen className="w-4 h-4 text-zinc-700 shrink-0" />
            <span className="text-xs font-medium text-zinc-800">Concept Tutor</span>
          </div>
          <div className="p-3 bg-white rounded-lg border border-zinc-200/80 shadow-2xs flex items-center gap-2.5">
            <Languages className="w-4 h-4 text-zinc-700 shrink-0" />
            <span className="text-xs font-medium text-zinc-800">Tanglish Support</span>
          </div>
          <div className="p-3 bg-white rounded-lg border border-zinc-200/80 shadow-2xs flex items-center gap-2.5">
            <Mic className="w-4 h-4 text-zinc-700 shrink-0" />
            <span className="text-xs font-medium text-zinc-800">Bilingual Voice</span>
          </div>
          <div className="p-3 bg-white rounded-lg border border-zinc-200/80 shadow-2xs flex items-center gap-2.5">
            <History className="w-4 h-4 text-zinc-700 shrink-0" />
            <span className="text-xs font-medium text-zinc-800">Saved History</span>
          </div>
        </div>
      </section>

      {/* Interactive Language Showcase */}
      <section id="languages" className="py-16 px-4 bg-zinc-100/70 border-y border-zinc-200/80">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-8">
            <h2 className="text-2xl sm:text-3xl font-semibold text-zinc-900 tracking-tight">
              One Assistant. Three Natural Communication Modes.
            </h2>
            <p className="mt-2 text-sm text-zinc-600">
              Never get stuck on technical jargon. Toggle effortlessly between Tanglish, Tamil, and
              English.
            </p>

            {/* Language Selector Buttons */}
            <div className="mt-6 inline-flex p-1 rounded-lg bg-zinc-200/70 border border-zinc-300/50">
              <button
                type="button"
                onClick={() => setActiveTab('tanglish')}
                className={`px-4 py-1.5 text-xs font-medium rounded-md transition-all ${
                  activeTab === 'tanglish'
                    ? 'bg-white text-zinc-900 shadow-2xs'
                    : 'text-zinc-600 hover:text-zinc-900'
                }`}
              >
                Tanglish (தமிங்கிலம்)
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('tamil')}
                className={`px-4 py-1.5 text-xs font-medium rounded-md transition-all ${
                  activeTab === 'tamil'
                    ? 'bg-white text-zinc-900 shadow-2xs'
                    : 'text-zinc-600 hover:text-zinc-900'
                }`}
              >
                Pure Tamil (தமிழ்)
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('english')}
                className={`px-4 py-1.5 text-xs font-medium rounded-md transition-all ${
                  activeTab === 'english'
                    ? 'bg-white text-zinc-900 shadow-2xs'
                    : 'text-zinc-600 hover:text-zinc-900'
                }`}
              >
                Clear English
              </button>
            </div>
          </div>

          {/* Interactive Card */}
          <div className="bg-white rounded-xl border border-zinc-200 shadow-sm p-6 sm:p-8">
            <div className="space-y-5">
              {/* User Query Simulation */}
              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-full bg-zinc-100 border border-zinc-200 flex items-center justify-center text-xs font-medium text-zinc-700 shrink-0">
                  You
                </div>
                <div className="bg-zinc-50 border border-zinc-200/80 rounded-lg p-3 text-sm text-zinc-800 flex-1">
                  <p className="font-medium text-zinc-900">“{currentDemo.userQuestion}”</p>
                </div>
              </div>

              {/* Kural Response Simulation */}
              <div className="flex items-start gap-3 pt-2">
                <div className="w-8 h-8 rounded-lg bg-zinc-900 text-emerald-400 flex items-center justify-center shrink-0">
                  <Volume2 className="w-4 h-4" />
                </div>
                <div className="space-y-3 flex-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-zinc-900">
                      {currentDemo.kuralTitle}
                    </span>
                    <span className="text-[11px] px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {currentDemo.badge}
                    </span>
                  </div>
                  <p className="text-sm text-zinc-700 leading-relaxed">{currentDemo.kuralReply}</p>

                  <div className="space-y-1.5 pt-1">
                    {currentDemo.points.map((pt, i) => (
                      <div key={i} className="flex items-center gap-2 text-xs text-zinc-600">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                        <span>{pt}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Core Platform Capabilities */}
      <section id="features" className="py-20 px-4 max-w-5xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-2xl sm:text-3xl font-semibold text-zinc-900 tracking-tight">
            Built for Academic Excellence
          </h2>
          <p className="mt-2 text-sm text-zinc-600 max-w-lg mx-auto">
            Everything an Indian student needs to understand demanding STEM coursework and excel in
            exams.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-xl border border-zinc-200 shadow-2xs hover:border-zinc-300 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-zinc-100 flex items-center justify-center text-zinc-800 mb-4">
              <BookOpen className="w-5 h-5" strokeWidth={1.5} />
            </div>
            <h3 className="text-base font-semibold text-zinc-900 mb-2">Structured AI Tutor</h3>
            <p className="text-sm text-zinc-600 leading-relaxed">
              Provides step-by-step algorithms, real-world Indian everyday examples, formula breakdowns,
              and practice questions for exam preparation.
            </p>
          </div>

          <div className="bg-white p-6 rounded-xl border border-zinc-200 shadow-2xs hover:border-zinc-300 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-zinc-100 flex items-center justify-center text-zinc-800 mb-4">
              <Languages className="w-5 h-5" strokeWidth={1.5} />
            </div>
            <h3 className="text-base font-semibold text-zinc-900 mb-2">AI Translator & Term Keeper</h3>
            <p className="text-sm text-zinc-600 leading-relaxed">
              Preserves standard industry terms like <em>CPU</em>, <em>Binary Search</em>, or{' '}
              <em>Backpropagation</em> without awkward literal translations that confuse students.
            </p>
          </div>

          <div className="bg-white p-6 rounded-xl border border-zinc-200 shadow-2xs hover:border-zinc-300 transition-colors">
            <div className="w-10 h-10 rounded-lg bg-zinc-100 flex items-center justify-center text-zinc-800 mb-4">
              <History className="w-5 h-5" strokeWidth={1.5} />
            </div>
            <h3 className="text-base font-semibold text-zinc-900 mb-2">Persistent Study History</h3>
            <p className="text-sm text-zinc-600 leading-relaxed">
              Every study session and doubt is securely saved to your account. Search past answers,
              rename conversations, and resume learning anytime.
            </p>
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section id="how-it-works" className="py-16 px-4 bg-zinc-100/60 border-t border-zinc-200/80">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl sm:text-3xl font-semibold text-zinc-900 tracking-tight">
              How KuralAI Works
            </h2>
            <p className="mt-2 text-sm text-zinc-600">
              Three simple steps from confusing concept to complete mastery.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            <div className="bg-white p-5 rounded-lg border border-zinc-200/90 shadow-2xs">
              <div className="w-7 h-7 rounded-md bg-zinc-900 text-white font-semibold text-xs flex items-center justify-center mb-3">
                1
              </div>
              <h4 className="text-sm font-semibold text-zinc-900 mb-1">Speak or Type</h4>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Click the microphone or type your question in English, Tamil script, or natural
                Tanglish phrasing.
              </p>
            </div>

            <div className="bg-white p-5 rounded-lg border border-zinc-200/90 shadow-2xs">
              <div className="w-7 h-7 rounded-md bg-zinc-900 text-white font-semibold text-xs flex items-center justify-center mb-3">
                2
              </div>
              <h4 className="text-sm font-semibold text-zinc-900 mb-1">Context Analysis</h4>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Kural analyzes your question, detects language and academic intent, and structures the
                pedagogical response.
              </p>
            </div>

            <div className="bg-white p-5 rounded-lg border border-zinc-200/90 shadow-2xs">
              <div className="w-7 h-7 rounded-md bg-zinc-900 text-white font-semibold text-xs flex items-center justify-center mb-3">
                3
              </div>
              <h4 className="text-sm font-semibold text-zinc-900 mb-1">Learn & Listen</h4>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Read structured formulas, examples, and practice questions, or listen to Kural’s
                clear audio voiceover.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Footer Banner */}
      <section className="py-16 px-4 bg-zinc-900 text-white text-center">
        <div className="max-w-2xl mx-auto">
          <h2 className="text-2xl sm:text-3xl font-semibold tracking-tight">
            Ready to master your syllabus in your own language?
          </h2>
          <p className="mt-3 text-sm text-zinc-400">
            Join Indian college students who use KuralAI to understand concepts faster and score
            higher in semester exams.
          </p>
          <div className="mt-6 flex items-center justify-center gap-3">
            <button
              type="button"
              onClick={onGetStarted}
              className="px-5 py-2 text-sm font-medium text-zinc-900 bg-white hover:bg-zinc-100 rounded-md transition-colors"
            >
              Create Free Account
            </button>
            <button
              type="button"
              onClick={onLogin}
              className="px-4 py-2 text-sm font-medium text-zinc-300 hover:text-white border border-zinc-700 rounded-md transition-colors"
            >
              Existing Student Login
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 border-t border-zinc-200 bg-white text-xs text-zinc-500">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-zinc-800">KuralAI</span>
            <span>&copy; {new Date().getFullYear()} KuralAI Learning Platform.</span>
          </div>
          <div className="flex items-center gap-4 text-zinc-500">
            <span>English &bull; தமிழ் &bull; Tanglish</span>
            <span>&bull;</span>
            <span>Voice-first Companion</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
