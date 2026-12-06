"use client";

import React, { useEffect, useState } from "react";
import { BookOpen, CheckCircle2, Circle, ExternalLink, Map, Plus } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function RoadmapPage() {
  const [roadmaps, setRoadmaps] = useState<any[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [targetRole, setTargetRole] = useState("Data Scientist");
  const [weeklyHours, setWeeklyHours] = useState(12);
  const [generating, setGenerating] = useState(false);

  const [customTitle, setCustomTitle] = useState("");
  const [customDesc, setCustomDesc] = useState("");
  const [addingCustom, setAddingCustom] = useState(false);

  async function loadRoadmaps() {
    const list = await apiFetch<any[]>("/api/roadmaps");
    setRoadmaps(list);
    if (list.length > 0 && !activeId) {
      setActiveId(list[0].id);
    }
  }

  useEffect(() => {
    if (typeof window !== "undefined") {
      const roleParam = new URLSearchParams(window.location.search).get("role");
      if (roleParam) setTargetRole(roleParam);
    }
    loadRoadmaps().catch(() => {});
  }, []);

  async function handleGenerate(e: React.FormEvent) {
    e.preventDefault();
    setGenerating(true);
    try {
      const created = await apiFetch<any>("/api/roadmaps/generate", {
        method: "POST",
        body: JSON.stringify({ target_role: targetRole, weekly_hours: Number(weeklyHours) || 10 }),
      });
      await loadRoadmaps();
      setActiveId(created.id);
    } finally {
      setGenerating(false);
    }
  }

  async function toggleMilestone(milestoneId: number, currentVal: boolean) {
    await apiFetch(`/api/roadmaps/milestones/${milestoneId}`, {
      method: "PATCH",
      body: JSON.stringify({ is_completed: !currentVal }),
    });
    await loadRoadmaps();
  }

  async function saveMilestoneNote(milestoneId: number, notes: string) {
    await apiFetch(`/api/roadmaps/milestones/${milestoneId}`, {
      method: "PATCH",
      body: JSON.stringify({ notes }),
    });
    await loadRoadmaps();
  }

  async function handleAddCustom(e: React.FormEvent) {
    e.preventDefault();
    if (!activeRoadmap || !customTitle.trim()) return;
    setAddingCustom(true);
    try {
      await apiFetch("/api/roadmaps/milestones/custom", {
        method: "POST",
        body: JSON.stringify({
          roadmap_id: activeRoadmap.id,
          phase_number: 1,
          phase_title: "Personal Milestones & Weekly Achievements",
          title: customTitle.trim(),
          description: customDesc.trim(),
          estimated_hours: 4,
        }),
      });
      setCustomTitle("");
      setCustomDesc("");
      await loadRoadmaps();
    } finally {
      setAddingCustom(false);
    }
  }

  const activeRoadmap = roadmaps.find((r) => r.id === activeId) || roadmaps[0];

  return (
    <AppShell
      title="Personalized Career Roadmap"
      subtitle="Phased learning plans with ESCO/O*NET alignment, verified official docs, and milestone tracking."
    >
      <div className="space-y-6">
        <form onSubmit={handleGenerate} className="cc-card p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Target Career Role</label>
              <input
                className="cc-input"
                required
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Weekly Learning Hours</label>
              <input
                type="number"
                min={2}
                max={60}
                className="cc-input"
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value))}
              />
            </div>
            <button type="submit" disabled={generating} className="cc-btn-primary py-2.5">
              <Map className="h-4 w-4" />
              {generating ? "Generating Roadmap..." : "Generate Personalized Roadmap"}
            </button>
          </div>
        </form>

        {roadmaps.length > 1 && (
          <div className="flex flex-wrap gap-2">
            {roadmaps.map((rm) => (
              <button
                key={rm.id}
                onClick={() => setActiveId(rm.id)}
                className={`rounded-xl px-3.5 py-2 text-xs font-medium border transition ${
                  rm.id === activeRoadmap?.id
                    ? "border-accent-cyan bg-accent-cyan/15 text-white"
                    : "border-charcoal-700 bg-charcoal-900 text-slate-300"
                }`}
              >
                {rm.target_role} ({rm.progress_percentage}%)
              </button>
            ))}
          </div>
        )}

        {!activeRoadmap ? (
          <div className="cc-card p-8 text-center text-sm text-slate-400">
            Generate your first personalized roadmap above to start tracking learning milestones.
          </div>
        ) : (
          <div className="space-y-6">
            <div className="cc-card p-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h2 className="text-xl font-bold text-white">{activeRoadmap.target_role}</h2>
                  <p className="text-sm text-slate-300 mt-1">{activeRoadmap.overview}</p>
                  <p className="text-xs text-slate-400 mt-2">
                    {activeRoadmap.estimated_total_weeks} weeks • {activeRoadmap.weekly_hours} hrs/week •{" "}
                    {activeRoadmap.esco_onet_alignment}
                  </p>
                </div>
                <div className="text-right shrink-0">
                  <div className="text-3xl font-extrabold text-accent-green">
                    {activeRoadmap.progress_percentage}%
                  </div>
                  <div className="text-xs text-slate-400">
                    {activeRoadmap.completed_milestones}/{activeRoadmap.total_milestones} milestones completed
                  </div>
                </div>
              </div>
              <div className="mt-4 h-2.5 w-full rounded-full bg-charcoal-900 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-accent-cyan via-accent-green to-accent-yellow transition-all"
                  style={{ width: `${activeRoadmap.progress_percentage}%` }}
                />
              </div>
            </div>

            {/* Milestones */}
            <div className="space-y-3">
              {activeRoadmap.milestones.map((m: any) => (
                <div
                  key={m.id}
                  className={`cc-card p-5 border transition ${
                    m.is_completed ? "border-accent-green/40 bg-charcoal-800/60" : "border-charcoal-600/70"
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <button
                      onClick={() => toggleMilestone(m.id, m.is_completed)}
                      aria-label={m.is_completed ? "Mark incomplete" : "Mark completed"}
                      className="mt-0.5 text-accent-green shrink-0"
                    >
                      {m.is_completed ? (
                        <CheckCircle2 className="h-6 w-6 text-accent-green" />
                      ) : (
                        <Circle className="h-6 w-6 text-slate-500 hover:text-accent-cyan" />
                      )}
                    </button>
                    <div className="flex-1 space-y-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div>
                          <span className="text-[11px] font-semibold uppercase tracking-wider text-accent-cyan">
                            {m.phase_title} • {m.week_label}
                          </span>
                          <h3
                            className={`text-base font-bold ${
                              m.is_completed ? "line-through text-slate-400" : "text-white"
                            }`}
                          >
                            {m.title}
                          </h3>
                        </div>
                        <span className="text-xs text-slate-400">{m.estimated_hours} hrs est.</span>
                      </div>

                      {m.description && <p className="text-sm text-slate-300">{m.description}</p>}

                      {m.skills_covered?.length > 0 && (
                        <div className="flex flex-wrap gap-1.5">
                          {m.skills_covered.map((s: string) => (
                            <span
                              key={s}
                              className="rounded-md bg-charcoal-900 border border-charcoal-700 px-2 py-0.5 text-xs text-slate-300"
                            >
                              {s}
                            </span>
                          ))}
                        </div>
                      )}

                      {m.resources?.length > 0 && (
                        <div className="flex flex-wrap gap-3 pt-1">
                          {m.resources.map((res: any) => (
                            <a
                              key={res.id}
                              href={res.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 text-xs text-accent-cyan hover:underline"
                            >
                              <BookOpen className="h-3.5 w-3.5" /> {res.title} ({res.provider}){" "}
                              <ExternalLink className="h-3 w-3" />
                            </a>
                          ))}
                        </div>
                      )}

                      <div className="pt-2">
                        <input
                          defaultValue={m.notes || ""}
                          onBlur={(e) => {
                            if (e.target.value !== (m.notes || "")) {
                              saveMilestoneNote(m.id, e.target.value);
                            }
                          }}
                          placeholder="Add weekly achievement note or reflection (saves on blur)..."
                          className="cc-input text-xs py-1.5"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Add Personal Milestone */}
            <form onSubmit={handleAddCustom} className="cc-card p-6 space-y-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Plus className="h-4 w-4 text-accent-yellow" /> Add Personal Milestone / Weekly Goal
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <input
                  className="cc-input"
                  required
                  value={customTitle}
                  onChange={(e) => setCustomTitle(e.target.value)}
                  placeholder="Milestone title (e.g. Deploy FastAPI project)"
                />
                <input
                  className="cc-input"
                  value={customDesc}
                  onChange={(e) => setCustomDesc(e.target.value)}
                  placeholder="Optional details or target outcome"
                />
                <button type="submit" disabled={addingCustom} className="cc-btn-secondary">
                  {addingCustom ? "Adding..." : "Add Personal Milestone"}
                </button>
              </div>
            </form>
          </div>
        )}
      </div>
    </AppShell>
  );
}
