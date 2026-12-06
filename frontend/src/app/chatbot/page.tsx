"use client";

import React, { useEffect, useRef, useState } from "react";
import { Bot, MessageSquarePlus, Send, Trash2, User as UserIcon } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function ChatbotPage() {
  const [conversations, setConversations] = useState<any[]>([]);
  const [activeConvId, setActiveConvId] = useState<number | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [input, setInput] = useState("");
  const [language, setLanguage] = useState("en");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  async function loadConversations() {
    const list = await apiFetch<any[]>("/api/chat/conversations");
    setConversations(list);
    if (list.length > 0 && !activeConvId) {
      setActiveConvId(list[0].id);
    }
  }

  useEffect(() => {
    loadConversations().catch(() => {});
    apiFetch<{ suggestions: string[] }>("/api/chat/suggestions")
      .then((r) => setSuggestions(r.suggestions))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!activeConvId) {
      setMessages([]);
      return;
    }
    apiFetch<{ messages: any[] }>(`/api/chat/conversations/${activeConvId}/messages`)
      .then((res) => setMessages(res.messages))
      .catch(() => {});
  }, [activeConvId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function handleNewChat() {
    const created = await apiFetch<any>("/api/chat/conversations", {
      method: "POST",
      body: JSON.stringify({ title: "New Career Chat", language }),
    });
    await loadConversations();
    setActiveConvId(created.id);
    setMessages([]);
  }

  async function handleDeleteConv(id: number) {
    await apiFetch(`/api/chat/conversations/${id}`, { method: "DELETE" });
    const rest = conversations.filter((c) => c.id !== id);
    setConversations(rest);
    setActiveConvId(rest[0]?.id || null);
  }

  async function sendMessage(textToSend: string) {
    if (!textToSend.trim() || sending) return;
    setError("");
    setSending(true);
    setInput("");
    try {
      const res = await apiFetch<any>("/api/chat/send", {
        method: "POST",
        body: JSON.stringify({
          conversation_id: activeConvId,
          message: textToSend.trim(),
          language,
        }),
      });
      if (!activeConvId) {
        setActiveConvId(res.conversation_id);
        await loadConversations();
      }
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
    } catch (err: any) {
      setError(err.message || "Could not send message.");
    } finally {
      setSending(false);
    }
  }

  return (
    <AppShell
      title="AI Career Chatbot"
      subtitle="Context-aware guidance powered by NVIDIA Nemotron using your profile, resume, and roadmap."
    >
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-5 h-[calc(100vh-11rem)] min-h-[540px]">
        {/* Chat History Sidebar */}
        <div className="cc-card p-4 flex flex-col justify-between overflow-hidden">
          <div className="space-y-3 overflow-y-auto">
            <button onClick={handleNewChat} className="cc-btn-primary w-full text-xs py-2.5">
              <MessageSquarePlus className="h-4 w-4" /> New Conversation
            </button>

            <div>
              <label className="block text-[11px] text-slate-400 mb-1">Response Language</label>
              <select
                className="cc-input text-xs py-1.5"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option value="en">English</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="te">Telugu (తెలుగు)</option>
              </select>
            </div>

            <div className="space-y-1.5 pt-2">
              {conversations.map((c) => (
                <div
                  key={c.id}
                  onClick={() => setActiveConvId(c.id)}
                  className={`flex items-center justify-between rounded-xl px-3 py-2 text-xs cursor-pointer border transition ${
                    c.id === activeConvId
                      ? "border-accent-cyan bg-accent-cyan/10 text-white"
                      : "border-charcoal-700 bg-charcoal-900/50 text-slate-300 hover:bg-charcoal-800"
                  }`}
                >
                  <span className="truncate">{c.title}</span>
                  <button
                    aria-label="Delete chat"
                    onClick={(ev) => {
                      ev.stopPropagation();
                      handleDeleteConv(c.id);
                    }}
                    className="text-slate-500 hover:text-rose-400 p-0.5 shrink-0"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Main Conversation Area */}
        <div className="cc-card lg:col-span-3 flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center space-y-4 max-w-xl mx-auto">
                <div className="h-12 w-12 rounded-2xl bg-accent-cyan/15 border border-accent-cyan/40 flex items-center justify-center text-accent-cyan">
                  <Bot className="h-6 w-6" />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-white">Ask CareerCompass AI anything</h2>
                  <p className="text-xs text-slate-400 mt-1">
                    I use your profile skills, goals, and roadmap to give honest, actionable guidance.
                  </p>
                </div>
                <div className="flex flex-wrap justify-center gap-2">
                  {suggestions.map((q, i) => (
                    <button
                      key={i}
                      onClick={() => sendMessage(q)}
                      className="rounded-xl border border-charcoal-600 bg-charcoal-900 px-3 py-2 text-xs text-slate-200 hover:border-accent-cyan transition text-left"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((m) => (
                <div
                  key={m.id}
                  className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  {m.role !== "user" && (
                    <div className="h-8 w-8 rounded-xl bg-accent-cyan/15 border border-accent-cyan/30 flex items-center justify-center text-accent-cyan shrink-0">
                      <Bot className="h-4 w-4" />
                    </div>
                  )}
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                      m.role === "user"
                        ? "bg-accent-pink/20 border border-accent-pink/40 text-white"
                        : "bg-charcoal-900 border border-charcoal-700 text-slate-200"
                    }`}
                  >
                    <div>{m.content}</div>
                    <div className="mt-1.5 text-[10px] text-slate-500 flex items-center gap-2">
                      <span>{new Date(m.created_at).toLocaleTimeString()}</span>
                      {m.model_used && <span>• {m.model_used}</span>}
                    </div>
                  </div>
                  {m.role === "user" && (
                    <div className="h-8 w-8 rounded-xl bg-accent-pink/15 border border-accent-pink/30 flex items-center justify-center text-accent-pink shrink-0">
                      <UserIcon className="h-4 w-4" />
                    </div>
                  )}
                </div>
              ))
            )}
            {sending && (
              <div className="flex items-center gap-2 text-xs text-accent-cyan">
                <div className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-accent-cyan border-t-transparent" />
                <span>CareerCompass AI is thinking...</span>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {error && <div className="px-5 py-2 text-xs text-rose-300 bg-rose-500/10">{error}</div>}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
            className="border-t border-charcoal-700 p-4 flex items-center gap-3 bg-charcoal-900/70"
          >
            <input
              className="cc-input flex-1"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about career paths, projects, resume keywords, or interview prep..."
            />
            <button type="submit" disabled={!input.trim() || sending} className="cc-btn-primary px-4 py-2.5">
              <Send className="h-4 w-4" />
            </button>
          </form>
        </div>
      </div>
    </AppShell>
  );
}
