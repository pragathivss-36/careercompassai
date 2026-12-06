"use client";

import React, { useEffect, useState } from "react";
import { ExternalLink, Github, Star } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function GitHubAnalyzerPage() {
  const [githubInput, setGithubInput] = useState("");
  const [targetRole, setTargetRole] = useState("Software / AI Engineer");
  const [history, setHistory] = useState<any[]>([]);
  const [active, setActive] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<any[]>("/api/github/history")
      .then((list) => {
        setHistory(list);
        if (list[0]) setActive(list[0]);
      })
      .catch(() => {});
  }, []);

  async function handleAnalyze(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await apiFetch<any>("/api/github/analyze", {
        method: "POST",
        body: JSON.stringify({ github_input: githubInput, target_role: targetRole }),
      });
      setHistory((prev) => [res, ...prev]);
      setActive(res);
    } catch (err: any) {
      setError(err.message || "GitHub analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  const langChartData = active
    ? Object.entries(active.languages_breakdown || {}).map(([lang, count]) => ({ lang, count }))
    : [];

  return (
    <AppShell
      title="GitHub & Portfolio Analyzer"
      subtitle="Integrates the official GitHub REST API to inspect public repositories, languages, and README quality."
    >
      <div className="space-y-6">
        <form onSubmit={handleAnalyze} className="cc-card p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
            <div>
              <label className="block text-xs text-slate-300 mb-1.5">GitHub Username or Profile URL</label>
              <input
                className="cc-input"
                required
                value={githubInput}
                onChange={(e) => setGithubInput(e.target.value)}
                placeholder="e.g. torvalds or https://github.com/octocat"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1.5">Target Career Role</label>
              <input
                className="cc-input"
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
              />
            </div>
            <button type="submit" disabled={loading} className="cc-btn-primary py-2.5">
              <Github className="h-4 w-4" />
              {loading ? "Inspecting Public GitHub..." : "Analyze GitHub Portfolio"}
            </button>
          </div>
          {error && <p className="text-sm text-rose-300 mt-3">{error}</p>}
        </form>

        {active && (
          <div className="space-y-6">
            {/* Public Data vs AI Inference Header */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="cc-card p-6 space-y-3">
                <span className="inline-block rounded-full bg-accent-cyan/15 text-accent-cyan px-2.5 py-0.5 text-[11px] font-semibold">
                  Verified Public GitHub API Data
                </span>
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-lg font-bold text-white">@{active.github_username}</h2>
                    <a
                      href={active.profile_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-xs text-accent-cyan hover:underline inline-flex items-center gap-1"
                    >
                      View on GitHub <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>
                  <div className="text-right">
                    <div className="text-3xl font-extrabold text-accent-green">{active.portfolio_score}</div>
                    <div className="text-[11px] text-slate-400">Portfolio Score</div>
                  </div>
                </div>
                <div className="grid grid-cols-3 gap-2 pt-2 text-center">
                  <div className="rounded-xl bg-charcoal-900 p-2">
                    <div className="text-sm font-bold text-white">{active.public_profile_data?.public_repos ?? 0}</div>
                    <div className="text-[10px] text-slate-400">Public Repos</div>
                  </div>
                  <div className="rounded-xl bg-charcoal-900 p-2">
                    <div className="text-sm font-bold text-white">{active.public_profile_data?.followers ?? 0}</div>
                    <div className="text-[10px] text-slate-400">Followers</div>
                  </div>
                  <div className="rounded-xl bg-charcoal-900 p-2">
                    <div className="text-sm font-bold text-white">
                      {active.readme_quality_summary?.repos_with_readme ?? 0}/
                      {active.readme_quality_summary?.sampled_repositories ?? 0}
                    </div>
                    <div className="text-[10px] text-slate-400">READMEs</div>
                  </div>
                </div>
                <p className="text-[11px] text-slate-500">{active.public_profile_data?.note}</p>
              </div>

              <div className="cc-card p-6 lg:col-span-2">
                <h3 className="text-base font-bold text-white mb-4">Public Languages Breakdown</h3>
                <div className="h-52">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={langChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#252c3d" />
                      <XAxis dataKey="lang" stroke="#cbd5e1" fontSize={12} />
                      <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#141823", borderColor: "#2b3346", color: "#f8fafc" }}
                      />
                      <Bar dataKey="count" fill="#34d399" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* AI-Inferred Portfolio Review */}
            <div className="cc-card p-6 space-y-4">
              <div className="flex items-center justify-between">
                <span className="inline-block rounded-full bg-accent-pink/15 text-accent-pink px-2.5 py-0.5 text-[11px] font-semibold">
                  AI-Inferred Portfolio Guidance ({active.model_used})
                </span>
              </div>
              <p className="text-sm text-slate-200">{active.career_relevance}</p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5 text-xs">
                <div className="rounded-xl bg-charcoal-900/70 border border-accent-green/30 p-4">
                  <h4 className="font-bold text-accent-green mb-2">Portfolio Strengths</h4>
                  <ul className="list-disc list-inside text-slate-300 space-y-1">
                    {active.ai_strengths.map((s: string, i: number) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-xl bg-charcoal-900/70 border border-accent-yellow/30 p-4">
                  <h4 className="font-bold text-accent-yellow mb-2">Improvement Suggestions &amp; Missing Elements</h4>
                  <ul className="list-disc list-inside text-slate-300 space-y-1">
                    {active.ai_improvement_suggestions.map((s: string, i: number) => (
                      <li key={i}>{s}</li>
                    ))}
                    {active.missing_portfolio_elements.map((m: string, i: number) => (
                      <li key={`m-${i}`} className="text-pink-200">{m}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* Public Repositories Inspected */}
            <div className="cc-card p-6">
              <h3 className="text-base font-bold text-white mb-4">Public Repositories Analyzed</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {active.repositories_analyzed.map((repo: any) => (
                  <a
                    key={repo.name}
                    href={repo.html_url}
                    target="_blank"
                    rel="noreferrer"
                    className="rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-4 hover:border-accent-cyan transition block"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm text-white">{repo.name}</span>
                      <span className="inline-flex items-center gap-1 text-xs text-accent-yellow">
                        <Star className="h-3.5 w-3.5" /> {repo.stargazers_count}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">{repo.description || "No repository description."}</p>
                    <div className="text-[11px] text-slate-500 mt-2">
                      Language: {repo.language}
                      {repo.has_readme !== null && ` • README: ${repo.has_readme ? "Present" : "Missing"}`}
                    </div>
                  </a>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
