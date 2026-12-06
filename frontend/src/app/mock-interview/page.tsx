"use client";

import React, { useEffect, useState } from "react";
import { Award, Mic, MicOff, Volume2 } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function MockInterviewPage() {
  const [sessions, setSessions] = useState<any[]>([]);
  const [active, setActive] = useState<any>(null);

  const [targetRole, setTargetRole] = useState("Full-Stack Software Engineer");
  const [experienceLevel, setExperienceLevel] = useState("Fresher / Student");
  const [interviewType, setInterviewType] = useState("Mixed");
  const [difficulty, setDifficulty] = useState("Medium");
  const [starting, setStarting] = useState(false);

  const [answerText, setAnswerText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const SR = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      setVoiceSupported(Boolean(SR));
    }
    apiFetch<any[]>("/api/interviews")
      .then((list) => {
        setSessions(list);
        if (list.length > 0) setActive(list[0]);
      })
      .catch(() => {});
  }, []);

  async function handleStart(e: React.FormEvent) {
    e.preventDefault();
    setStarting(true);
    setError("");
    try {
      const created = await apiFetch<any>("/api/interviews/start", {
        method: "POST",
        body: JSON.stringify({
          target_role: targetRole,
          experience_level: experienceLevel,
          interview_type: interviewType,
          difficulty,
          total_questions: 5,
        }),
      });
      setSessions((prev) => [created, ...prev]);
      setActive(created);
      setAnswerText("");
    } catch (err: any) {
      setError(err.message || "Could not start mock interview.");
    } finally {
      setStarting(false);
    }
  }

  function speakQuestion(text: string) {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      window.speechSynthesis.speak(utter);
    }
  }

  function toggleVoiceDictation() {
    if (typeof window === "undefined") return;
    const SR = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SR) return;
    const recognition = new SR();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    setListening(true);
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setAnswerText((prev) => (prev ? `${prev} ${transcript}` : transcript));
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    recognition.start();
  }

  async function handleSubmitAnswer(questionNumber: number) {
    if (!active || !answerText.trim()) return;
    setSubmitting(true);
    setError("");
    try {
      const updated = await apiFetch<any>(`/api/interviews/${active.id}/answer`, {
        method: "POST",
        body: JSON.stringify({
          question_number: questionNumber,
          user_answer: answerText.trim(),
        }),
      });
      setActive(updated);
      setSessions((prev) => prev.map((s) => (s.id === updated.id ? updated : s)));
      setAnswerText("");
    } catch (err: any) {
      setError(err.message || "Failed to evaluate answer.");
    } finally {
      setSubmitting(false);
    }
  }

  const currentQuestion =
    active?.questions?.find((q: any) => !q.user_answer) ||
    active?.questions?.[active.questions.length - 1];

  return (
    <AppShell
      title="AI Mock Interview Coach"
      subtitle="One-question-at-a-time practice with 5-dimension rubric evaluation, stronger examples, and voice dictation."
    >
      <div className="space-y-6">
        <form onSubmit={handleStart} className="cc-card p-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
            <div>
              <label className="block text-xs text-slate-300 mb-1">Target Role</label>
              <input className="cc-input" value={targetRole} onChange={(e) => setTargetRole(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Experience Level</label>
              <select className="cc-input" value={experienceLevel} onChange={(e) => setExperienceLevel(e.target.value)}>
                <option>Fresher / Student</option>
                <option>Intern</option>
                <option>0-2 Years</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Type</label>
              <select className="cc-input" value={interviewType} onChange={(e) => setInterviewType(e.target.value)}>
                <option value="Technical">Technical</option>
                <option value="HR">HR</option>
                <option value="Mixed">Mixed</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Difficulty</label>
              <select className="cc-input" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
                <option value="Hard">Hard</option>
              </select>
            </div>
            <button type="submit" disabled={starting} className="cc-btn-primary py-2.5">
              {starting ? "Preparing..." : "Start New Interview"}
            </button>
          </div>
          {error && <p className="text-sm text-rose-300 mt-3">{error}</p>}
        </form>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* History List */}
          <div className="cc-card p-4 space-y-2 h-fit">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Interview History</h2>
            {sessions.length === 0 ? (
              <p className="text-xs text-slate-500">No interview sessions yet.</p>
            ) : (
              sessions.map((s) => (
                <button
                  key={s.id}
                  onClick={() => setActive(s)}
                  className={`w-full text-left rounded-xl p-3 border text-xs transition ${
                    active?.id === s.id
                      ? "border-accent-cyan bg-accent-cyan/10 text-white"
                      : "border-charcoal-700 bg-charcoal-900/60 text-slate-300"
                  }`}
                >
                  <div className="font-semibold truncate">{s.target_role}</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">
                    {s.interview_type} • {s.difficulty} •{" "}
                    {s.average_score !== null ? `${s.average_score}/10` : s.status}
                  </div>
                </button>
              ))
            )}
          </div>

          {/* Active Interview Question & Feedback */}
          <div className="lg:col-span-3 space-y-5">
            {active && currentQuestion && (
              <div className="cc-card p-6 space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-accent-pink">
                    Question {currentQuestion.question_number} of {active.total_questions} ({currentQuestion.question_category})
                  </span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => speakQuestion(currentQuestion.question_text)}
                      className="cc-btn-secondary text-xs py-1.5 px-3"
                    >
                      <Volume2 className="h-3.5 w-3.5 text-accent-cyan" /> Read Aloud
                    </button>
                    {active.average_score !== null && (
                      <span className="text-xs font-bold text-accent-green">
                        Avg Score: {active.average_score}/10
                      </span>
                    )}
                  </div>
                </div>

                <h3 className="text-lg font-bold text-white">{currentQuestion.question_text}</h3>

                {!currentQuestion.user_answer ? (
                  <div className="space-y-3">
                    <textarea
                      rows={5}
                      className="cc-input"
                      value={answerText}
                      onChange={(e) => setAnswerText(e.target.value)}
                      placeholder="Type your structured answer here (or use Voice Dictation if supported in your browser)..."
                    />
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      {voiceSupported ? (
                        <button
                          type="button"
                          onClick={toggleVoiceDictation}
                          className="cc-btn-secondary text-xs"
                        >
                          {listening ? (
                            <>
                              <MicOff className="h-4 w-4 text-accent-pink animate-pulse" /> Listening...
                            </>
                          ) : (
                            <>
                              <Mic className="h-4 w-4 text-accent-cyan" /> Voice Dictation
                            </>
                          )}
                        </button>
                      ) : (
                        <span className="text-xs text-slate-500">Voice input unavailable in this browser; text mode active.</span>
                      )}
                      <button
                        onClick={() => handleSubmitAnswer(currentQuestion.question_number)}
                        disabled={submitting || answerText.trim().length < 5}
                        className="cc-btn-primary"
                      >
                        {submitting ? "Evaluating Answer..." : "Submit Answer for Rubric Review"}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="rounded-xl border border-accent-green/30 bg-charcoal-900/70 p-4 text-sm text-accent-green">
                    All questions in this interview session have been answered! Review your rubric feedback below or start a new session.
                  </div>
                )}
              </div>
            )}

            {/* Evaluated Questions Feedback */}
            {active?.questions
              ?.filter((q: any) => q.user_answer)
              .reverse()
              .map((q: any) => (
                <div key={q.id} className="cc-card p-6 space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="text-sm font-bold text-white">
                      Q{q.question_number}: {q.question_text}
                    </div>
                    <span className="inline-flex items-center gap-1 rounded-full bg-accent-green/15 px-3 py-1 text-sm font-bold text-accent-green shrink-0">
                      <Award className="h-4 w-4" /> {q.overall_score}/10
                    </span>
                  </div>

                  <div className="rounded-xl bg-charcoal-900 p-3 text-xs text-slate-300">
                    <strong>Your Answer:</strong> {q.user_answer}
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                    {Object.entries(q.rubric_scores || {}).map(([k, v]: [string, any]) => (
                      <div key={k} className="rounded-xl border border-charcoal-700 bg-charcoal-900/60 p-2.5 text-center">
                        <div className="text-sm font-bold text-accent-cyan">{v}/10</div>
                        <div className="text-[11px] text-slate-400 capitalize">{k.replace(/_/g, " ")}</div>
                      </div>
                    ))}
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                    <div>
                      <div className="font-semibold text-accent-green mb-1">Strengths</div>
                      <ul className="list-disc list-inside text-slate-300 space-y-1">
                        {q.strengths.map((s: string, i: number) => (
                          <li key={i}>{s}</li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <div className="font-semibold text-accent-yellow mb-1">Suggested Improvements</div>
                      <ul className="list-disc list-inside text-slate-300 space-y-1">
                        {q.suggested_improvements.map((s: string, i: number) => (
                          <li key={i}>{s}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  <div className="rounded-xl border border-accent-cyan/30 bg-accent-cyan/5 p-3.5 text-xs text-slate-200">
                    <strong className="text-accent-cyan">Example of a Stronger Answer: </strong>
                    {q.stronger_example_answer}
                  </div>
                </div>
              ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
