"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Award,
  Briefcase,
  CheckCircle2,
  Compass,
  FileSearch,
  Map,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function DashboardPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/dashboard")
      .then(setData)
      .catch((err) => setError(err.message || "Failed to load dashboard."))
      .finally(() => setLoading(false));
  }, []);

  const appChartData = data
    ? Object.entries(data.applications_summary.by_status).map(([status, count]) => ({
        status,
        count,
      }))
    : [];

  return (
    <AppShell
      title={data ? `Welcome back, ${data.welcome_name}` : "Progress Dashboard"}
      subtitle="Live metrics derived directly from your profile, resume, roadmap, interviews, and applications."
    >
      {loading && <div className="cc-card p-8 text-slate-400">Loading your career analytics...</div>}
      {error && (
        <div className="cc-card p-6 border-rose-500/40 text-rose-200 text-sm">{error}</div>
      )}

      {data && (
        <div className="space-y-6">
          {/* Top KPI Row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="cc-card p-5">
              <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
                <span>Profile Completion</span>
                <Compass className="h-4 w-4 text-accent-cyan" />
              </div>
              <div className="text-2xl font-bold text-white">{data.profile_completion}%</div>
              <div className="mt-2 h-2 w-full rounded-full bg-charcoal-900 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-accent-cyan to-accent-green"
                  style={{ width: `${data.profile_completion}%` }}
                />
              </div>
              <p className="text-xs text-slate-400 mt-2">
                {data.technical_skills_count} tech • {data.soft_skills_count} soft skills
              </p>
            </div>

            <div className="cc-card p-5">
              <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
                <span>Resume ATS Guidance</span>
                <FileSearch className="h-4 w-4 text-accent-pink" />
              </div>
              <div className="text-2xl font-bold text-white">
                {data.resume_summary.ats_score !== null ? `${data.resume_summary.ats_score}/100` : "Not Analyzed"}
              </div>
              <p className="text-xs text-slate-400 mt-2 truncate">
                {data.resume_summary.filename || "Upload PDF or DOCX resume"}
              </p>
              <Link href="/resume-analyzer" className="text-xs text-accent-pink hover:underline mt-1 inline-block">
                Open Resume Analyzer →
              </Link>
            </div>

            <div className="cc-card p-5">
              <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
                <span>Roadmap Completion</span>
                <Map className="h-4 w-4 text-accent-green" />
              </div>
              <div className="text-2xl font-bold text-white">{data.roadmap_summary.completion_percentage}%</div>
              <div className="mt-2 h-2 w-full rounded-full bg-charcoal-900 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-accent-yellow to-accent-green"
                  style={{ width: `${data.roadmap_summary.completion_percentage}%` }}
                />
              </div>
              <p className="text-xs text-slate-400 mt-2">
                {data.roadmap_summary.completed_milestones}/{data.roadmap_summary.total_milestones} milestones • Goal:{" "}
                <span className="text-slate-200">{data.career_goal}</span>
              </p>
            </div>

            <div className="cc-card p-5">
              <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
                <span>Applications Tracked</span>
                <Briefcase className="h-4 w-4 text-accent-yellow" />
              </div>
              <div className="text-2xl font-bold text-white">{data.applications_summary.total}</div>
              <p className="text-xs text-slate-400 mt-2">
                {data.applications_summary.by_status.Interview || 0} in Interview •{" "}
                {data.applications_summary.by_status.Selected || 0} Selected
              </p>
              <Link href="/applications" className="text-xs text-accent-yellow hover:underline mt-1 inline-block">
                Manage Applications →
              </Link>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="cc-card p-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-base font-bold text-white">Job Application Funnel</h2>
                  <p className="text-xs text-slate-400">Real statuses from your Application Tracker</p>
                </div>
                <Briefcase className="h-4 w-4 text-accent-cyan" />
              </div>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={appChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#252c3d" />
                    <XAxis dataKey="status" stroke="#94a3b8" fontSize={12} />
                    <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                    <Tooltip
                      contentStyle={{ backgroundColor: "#141823", borderColor: "#2b3346", color: "#f8fafc" }}
                    />
                    <Bar dataKey="count" fill="#22d3ee" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="cc-card p-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-base font-bold text-white">Mock Interview Score Progression</h2>
                  <p className="text-xs text-slate-400">Average rubric score (0–10) across sessions</p>
                </div>
                <TrendingUp className="h-4 w-4 text-accent-pink" />
              </div>
              {data.interview_trend.length === 0 ? (
                <div className="h-60 flex flex-col items-center justify-center text-center text-sm text-slate-400">
                  <p>No scored mock interviews yet.</p>
                  <Link href="/mock-interview" className="cc-btn-secondary mt-3 text-xs">
                    Start First Mock Interview
                  </Link>
                </div>
              ) : (
                <div className="h-60">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data.interview_trend}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#252c3d" />
                      <XAxis dataKey="session" stroke="#94a3b8" fontSize={11} />
                      <YAxis domain={[0, 10]} stroke="#94a3b8" fontSize={12} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#141823", borderColor: "#2b3346", color: "#f8fafc" }}
                      />
                      <Line type="monotone" dataKey="score" stroke="#f43f8e" strokeWidth={2.5} dot={{ r: 4 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          {/* Next Actions, Top Career Matches, Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="cc-card p-6">
              <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-accent-green" /> Recommended Next Actions
              </h2>
              <div className="space-y-3">
                {data.recommended_next_actions.length === 0 ? (
                  <p className="text-sm text-slate-400">You&apos;re up to date across your core modules!</p>
                ) : (
                  data.recommended_next_actions.map((act: any, idx: number) => (
                    <Link
                      key={idx}
                      href={act.href}
                      className="flex items-center justify-between rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-3 hover:border-accent-cyan transition"
                    >
                      <span className="text-sm text-slate-200">{act.title}</span>
                      <ArrowRight className="h-4 w-4 text-accent-cyan shrink-0" />
                    </Link>
                  ))
                )}
              </div>
            </div>

            <div className="cc-card p-6">
              <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-accent-yellow" /> Top Career Matches
              </h2>
              {data.top_recommendations.length === 0 ? (
                <div className="text-sm text-slate-400 space-y-3">
                  <p>No career recommendations generated yet.</p>
                  <Link href="/career-discovery" className="cc-btn-secondary text-xs">
                    Run Career Discovery
                  </Link>
                </div>
              ) : (
                <div className="space-y-3">
                  {data.top_recommendations.map((rec: any, idx: number) => (
                    <div key={idx} className="rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-white">{rec.career_title}</span>
                        <span className="text-xs font-bold text-accent-green">{rec.match_score}%</span>
                      </div>
                      <p className="text-xs text-slate-400 mt-1">
                        {rec.category} • {rec.missing_skills_count} skills to acquire
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="cc-card p-6">
              <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
                <Award className="h-4 w-4 text-accent-pink" /> Recent Activity
              </h2>
              {data.recent_activities.length === 0 ? (
                <p className="text-sm text-slate-400">Your activity log will appear here as you use each tool.</p>
              ) : (
                <div className="space-y-3">
                  {data.recent_activities.map((item: any, idx: number) => (
                    <Link
                      key={idx}
                      href={item.href}
                      className="block rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-3 hover:border-accent-pink/50 transition"
                    >
                      <div className="text-xs font-medium text-slate-200">{item.title}</div>
                      <div className="text-[11px] text-slate-500 mt-1">
                        {new Date(item.timestamp).toLocaleString()}
                      </div>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
