"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { BookOpen, ExternalLink, Target } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function CareerGapPage() {
  const [targetRole, setTargetRole] = useState("Data Scientist");
  const [customSkills, setCustomSkills] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const params = new URLSearchParams(window.location.search);
      const roleParam = params.get("role");
      if (roleParam) setTargetRole(roleParam);
    }
  }, []);

  async function handleAnalyze(e?: React.FormEvent) {
    if (e) e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const customList = customSkills
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await apiFetch("/api/career-gap/analyze", {
        method: "POST",
        body: JSON.stringify({
          target_role: targetRole,
          custom_required_skills: customList.length ? customList : null,
        }),
      });
      setResult(res);
    } catch (err: any) {
      setError(err.message || "Gap analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  const barColors = ["#34d399", "#f43f8e", "#facc15"];

  return (
    <AppShell
      title="AI Career Gap Detector"
      subtitle="Compare your existing profile & resume skills against target career competencies."
    >
      <div className="space-y-6">
        <form onSubmit={handleAnalyze} className="cc-card p-6 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Target Role</label>
              <input
                className="cc-input"
                required
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                placeholder="e.g. Data Scientist, AI Engineer, Cloud Engineer"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Custom Required Skills (Optional, comma-separated)
              </label>
              <input
                className="cc-input"
                value={customSkills}
                onChange={(e) => setCustomSkills(e.target.value)}
                placeholder="Leave blank to use standard role benchmark"
              />
            </div>
            <button type="submit" disabled={loading} className="cc-btn-primary py-2.5">
              <Target className="h-4 w-4" />
              {loading ? "Detecting Skill Gaps..." : "Detect Skill Gaps"}
            </button>
          </div>
          {error && <p className="text-sm text-rose-300">{error}</p>}
        </form>

        {result && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="cc-card p-6 flex flex-col justify-between">
                <div>
                  <span className="text-xs text-accent-cyan font-medium">{result.target_role}</span>
                  <div className="text-4xl font-extrabold text-white mt-2">{result.readiness_percentage}%</div>
                  <div className="text-xs text-slate-400 mt-1">Baseline Role Readiness</div>
                  <p className="text-sm text-slate-300 mt-4">{result.improvement_strategy}</p>
                </div>
                <div className="pt-4 mt-4 border-t border-charcoal-700 flex items-center justify-between text-xs">
                  <span className="text-slate-500 truncate">{result.esco_onet_reference}</span>
                  <Link
                    href={`/roadmap?role=${encodeURIComponent(result.target_role)}`}
                    className="text-accent-green font-semibold hover:underline shrink-0"
                  >
                    Build Roadmap →
                  </Link>
                </div>
              </div>

              <div className="cc-card p-6 lg:col-span-2">
                <h2 className="text-base font-bold text-white mb-4">Skill Gap Distribution</h2>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={result.chart_data}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#252c3d" />
                      <XAxis dataKey="category" stroke="#cbd5e1" fontSize={12} />
                      <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#141823", borderColor: "#2b3346", color: "#f8fafc" }}
                      />
                      <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                        {result.chart_data.map((_: any, idx: number) => (
                          <Cell key={idx} fill={barColors[idx % barColors.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div className="cc-card p-5 border-accent-green/30">
                <h3 className="text-sm font-bold text-accent-green mb-3">
                  Existing Skills ({result.existing_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {result.existing_skills.map((s: string) => (
                    <span
                      key={s}
                      className="rounded-lg bg-accent-green/10 border border-accent-green/30 px-2.5 py-1 text-xs text-emerald-200"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div className="cc-card p-5 border-accent-pink/30">
                <h3 className="text-sm font-bold text-accent-pink mb-3">
                  Missing Skills ({result.missing_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {result.missing_skills.map((s: string) => (
                    <span
                      key={s}
                      className="rounded-lg bg-accent-pink/10 border border-accent-pink/30 px-2.5 py-1 text-xs text-pink-200"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div className="cc-card p-5 border-accent-yellow/30">
                <h3 className="text-sm font-bold text-accent-yellow mb-3">
                  Needs Improvement ({result.needs_improvement.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {result.needs_improvement.map((s: string) => (
                    <span
                      key={s}
                      className="rounded-lg bg-accent-yellow/10 border border-accent-yellow/30 px-2.5 py-1 text-xs text-yellow-200"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="cc-card p-6">
                <h3 className="text-base font-bold text-white mb-3">Suggested Bridge Projects</h3>
                <ul className="list-disc list-inside text-sm text-slate-300 space-y-2">
                  {result.suggested_projects.map((p: string, i: number) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>
              <div className="cc-card p-6">
                <h3 className="text-base font-bold text-white mb-3">Verified Learning Resources</h3>
                <div className="space-y-2.5">
                  {result.recommended_resources.map((res: any, i: number) => (
                    <a
                      key={i}
                      href={res.url}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center justify-between rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-3 text-sm hover:border-accent-cyan transition"
                    >
                      <span className="flex items-center gap-2 text-slate-200">
                        <BookOpen className="h-4 w-4 text-accent-cyan" /> {res.title} ({res.provider})
                      </span>
                      <ExternalLink className="h-4 w-4 text-slate-400" />
                    </a>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
