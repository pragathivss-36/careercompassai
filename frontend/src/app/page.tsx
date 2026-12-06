"use client";

import Link from "next/link";
import {
  ArrowRight,
  Bot,
  Briefcase,
  CheckCircle2,
  Compass,
  FileSearch,
  Github,
  Map,
  Mic,
  ShieldCheck,
  Sparkles,
  Target,
} from "lucide-react";
import { useAuth } from "@/components/AuthProvider";

const CAPABILITIES = [
  {
    icon: FileSearch,
    title: "AI Resume & ATS Analyzer",
    desc: "Upload PDF or DOCX resumes, extract sections, get transparent 0–100 ATS guidance, JD keyword gaps, and factual DOCX downloads.",
    color: "text-accent-pink",
  },
  {
    icon: Sparkles,
    title: "Intelligent Career Discovery",
    desc: "Explainable career recommendations mapped to your skills, degree, and interests across AI, ML, Data Science, Cloud, Cyber & Design.",
    color: "text-accent-yellow",
  },
  {
    icon: Target,
    title: "Career Gap Detector",
    desc: "Visual skill-gap charts comparing your current strengths against target role requirements with prioritized projects.",
    color: "text-accent-cyan",
  },
  {
    icon: Map,
    title: "Personalized Career Roadmap",
    desc: "Phase-by-phase learning plans aligned with ESCO/O*NET references, verified docs, custom milestones, and progress tracking.",
    color: "text-accent-green",
  },
  {
    icon: Bot,
    title: "AI Career Chatbot",
    desc: "Context-aware mentor using your profile, resume, and roadmap in English, Hindi, or Telugu with saved chat history.",
    color: "text-accent-cyan",
  },
  {
    icon: Mic,
    title: "AI Mock Interview Coach",
    desc: "Technical, HR, and Mixed mock interviews with 5-dimension rubric scoring, stronger answer examples, and voice mode.",
    color: "text-accent-pink",
  },
  {
    icon: Briefcase,
    title: "Job Discovery & Tracker",
    desc: "Filter opportunities, match JDs against your resume, generate factual cover letters, and track applications with alerts.",
    color: "text-accent-yellow",
  },
  {
    icon: Github,
    title: "GitHub Portfolio Analyzer",
    desc: "Inspect real public GitHub REST API data, language distribution, and README quality with AI-powered portfolio improvements.",
    color: "text-accent-green",
  },
];

export default function LandingPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-charcoal-950 text-slate-100">
      {/* Top Navbar */}
      <header className="border-b border-charcoal-800 bg-charcoal-950/90 backdrop-blur sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 py-4 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-accent-pink via-accent-yellow to-accent-cyan text-slate-950 font-bold shadow">
              <Compass className="h-5 w-5" />
            </div>
            <div>
              <div className="font-bold text-white text-base leading-tight">CareerCompass AI</div>
              <div className="text-xs text-accent-cyan">Navigate Your Future. Discover Your Potential.</div>
            </div>
          </Link>

          <div className="flex items-center gap-3">
            {user ? (
              <Link href="/dashboard" className="cc-btn-primary">
                Open Dashboard <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link href="/login" className="cc-btn-secondary">
                  Log In
                </Link>
                <Link href="/signup" className="cc-btn-primary">
                  Get Started Free <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden py-16 sm:py-24 px-4 sm:px-8">
        <div className="absolute -top-24 left-1/2 -translate-x-1/2 w-[700px] h-[350px] bg-gradient-to-r from-accent-pink/20 via-accent-cyan/15 to-accent-green/20 blur-3xl rounded-full pointer-events-none" />
        <div className="max-w-5xl mx-auto text-center relative">
          <div className="inline-flex items-center gap-2 rounded-full border border-charcoal-600 bg-charcoal-900/90 px-4 py-1.5 text-xs font-medium text-accent-yellow mb-6">
            <Sparkles className="h-3.5 w-3.5" />
            <span>PromptWars × Narayana 2026 • Built by Pragathi, Narayana Engineering College, Nellore</span>
          </div>

          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white leading-tight">
            Navigate Your Future.{" "}
            <span className="bg-gradient-to-r from-accent-pink via-accent-yellow to-accent-cyan bg-clip-text text-transparent">
              Discover Your Potential.
            </span>
          </h1>

          <p className="mt-6 text-base sm:text-lg text-slate-300 max-w-3xl mx-auto leading-relaxed">
            CareerCompass AI is a full-stack career development platform powered by OpenRouter &amp; NVIDIA Nemotron.
            Analyze your resume transparently, detect skill gaps, build an ESCO/O*NET-aligned learning roadmap, practice
            AI mock interviews, audit your GitHub portfolio, and track job applications—all in one place.
          </p>

          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <Link href={user ? "/dashboard" : "/signup"} className="cc-btn-primary px-6 py-3 text-base">
              {user ? "Go to Dashboard" : "Create Free Account"} <ArrowRight className="h-4 w-4" />
            </Link>
            <Link href="/login" className="cc-btn-secondary px-6 py-3 text-base">
              Sign In to Existing Account
            </Link>
          </div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-8 py-12">
        <div className="text-center mb-12">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">End-to-End AI Career Suite</h2>
          <p className="text-slate-400 mt-2 text-sm sm:text-base">
            Every module connects to persistent storage and real backend intelligence—no static mockups.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {CAPABILITIES.map((cap) => {
            const Icon = cap.icon;
            return (
              <div
                key={cap.title}
                className="cc-card p-6 hover:border-accent-cyan/50 transition group"
              >
                <div className={`mb-4 inline-flex rounded-xl bg-charcoal-900 p-3 border border-charcoal-700 ${cap.color}`}>
                  <Icon className="h-6 w-6" />
                </div>
                <h3 className="text-base font-bold text-white mb-2">{cap.title}</h3>
                <p className="text-sm text-slate-400 leading-relaxed">{cap.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Responsible AI & Privacy Banner */}
      <section className="max-w-6xl mx-auto px-4 sm:px-8 py-12">
        <div className="cc-card p-8 border-accent-green/30 bg-gradient-to-br from-charcoal-800 to-charcoal-900">
          <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div className="space-y-3 max-w-3xl">
              <div className="inline-flex items-center gap-2 text-accent-green text-sm font-semibold">
                <ShieldCheck className="h-5 w-5" />
                <span>Responsible AI &amp; Data Privacy First</span>
              </div>
              <h3 className="text-xl font-bold text-white">Transparent Guidance, Factual Accuracy, Zero Fabrications</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm text-slate-300 pt-1">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-accent-green shrink-0" />
                  <span>Explainable ATS &amp; job match breakdowns</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-accent-green shrink-0" />
                  <span>Private resume storage with instant deletion</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-accent-green shrink-0" />
                  <span>Never invents qualifications or guarantees jobs</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-accent-green shrink-0" />
                  <span>Visible job sources &amp; verified documentation</span>
                </div>
              </div>
            </div>
            <Link href="/signup" className="cc-btn-primary shrink-0">
              Start Your Journey <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </section>

      <footer className="border-t border-charcoal-800 py-8 text-center text-xs text-slate-500 px-4">
        CareerCompass AI • PromptWars × Narayana 2026 • Project Owner: Pragathi, Narayana Engineering College, Nellore
      </footer>
    </div>
  );
}
