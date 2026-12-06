"use client";

import React, { useEffect, useState } from "react";
import { Bookmark, Briefcase, ExternalLink, RefreshCw, Search, Sparkles } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function JobsPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [q, setQ] = useState("");
  const [location, setLocation] = useState("");
  const [jobType, setJobType] = useState("all");
  const [recommendedOnly, setRecommendedOnly] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  // Job Match Analyzer
  const [matchTitle, setMatchTitle] = useState("");
  const [matchJD, setMatchJD] = useState("");
  const [matchResult, setMatchResult] = useState<any>(null);
  const [matching, setMatching] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");

  async function loadJobs() {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (location) params.set("location", location);
    if (jobType !== "all") params.set("job_type", jobType);
    if (recommendedOnly) params.set("recommended_only", "true");
    const res = await apiFetch<{ jobs: any[] }>(`/api/jobs?${params.toString()}`);
    setJobs(res.jobs);
  }

  useEffect(() => {
    loadJobs().catch(() => {});
  }, [recommendedOnly, jobType]);

  async function handleRefreshFeed() {
    setRefreshing(true);
    setStatusMsg("");
    try {
      const res = await apiFetch<{ message: string }>("/api/jobs/refresh", { method: "POST" });
      setStatusMsg(res.message);
      await loadJobs();
    } finally {
      setRefreshing(false);
    }
  }

  async function toggleSave(jobId: number) {
    const res = await apiFetch<{ saved: boolean }>(`/api/jobs/${jobId}/save`, { method: "POST" });
    setJobs((prev) => prev.map((j) => (j.id === jobId ? { ...j, is_saved: res.saved } : j)));
  }

  async function addToTracker(job: any) {
    await apiFetch("/api/applications", {
      method: "POST",
      body: JSON.stringify({
        job_listing_id: job.id,
        company: job.company,
        position: job.title,
        location: job.location,
        application_date: new Date().toISOString().slice(0, 10),
        job_url: job.application_url,
        status: "Saved",
      }),
    });
    setStatusMsg(`Added "${job.title}" to your Application Tracker.`);
  }

  async function handleMatchSubmit(e: React.FormEvent) {
    e.preventDefault();
    setMatching(true);
    try {
      const res = await apiFetch("/api/jobs/match", {
        method: "POST",
        body: JSON.stringify({ target_title: matchTitle, job_description: matchJD }),
      });
      setMatchResult(res);
    } finally {
      setMatching(false);
    }
  }

  return (
    <AppShell
      title="Job & Internship Discovery + Match Analyzer"
      subtitle="Search opportunities, sync permitted public feeds, and compare any job description against your resume."
    >
      <div className="space-y-8">
        {statusMsg && (
          <div className="rounded-xl border border-accent-cyan/40 bg-accent-cyan/10 p-3 text-xs text-cyan-100">
            {statusMsg}
          </div>
        )}

        {/* Search & Filter Controls */}
        <div className="cc-card p-5 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <input
              className="cc-input"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search role, company, or skill..."
            />
            <input
              className="cc-input"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Location (e.g. Hyderabad, Remote)"
            />
            <select className="cc-input" value={jobType} onChange={(e) => setJobType(e.target.value)}>
              <option value="all">All Job Types</option>
              <option value="internship">Internship</option>
              <option value="fresher">Fresher</option>
              <option value="full-time">Full-Time</option>
            </select>
            <div className="flex gap-2">
              <button onClick={loadJobs} className="cc-btn-primary flex-1">
                <Search className="h-4 w-4" /> Search
              </button>
              <button onClick={handleRefreshFeed} disabled={refreshing} className="cc-btn-secondary" title="Sync live Remotive feed">
                <RefreshCw className={`h-4 w-4 ${refreshing ? "animate-spin" : ""}`} />
              </button>
            </div>
          </div>
          <label className="inline-flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
            <input
              type="checkbox"
              checked={recommendedOnly}
              onChange={(e) => setRecommendedOnly(e.target.checked)}
              className="rounded border-charcoal-600 bg-charcoal-900"
            />
            <span>Show personalized top matches first (&gt;= 25% match)</span>
          </label>
        </div>

        {/* Job Match Analyzer */}
        <div className="cc-card p-6 space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-accent-pink" /> Job Description Match Analyzer
          </h2>
          <form onSubmit={handleMatchSubmit} className="space-y-3">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <input
                className="cc-input md:col-span-2"
                required
                value={matchTitle}
                onChange={(e) => setMatchTitle(e.target.value)}
                placeholder="Target Job Title (e.g. Junior Python Backend Engineer)"
              />
              <button type="submit" disabled={matching} className="cc-btn-primary">
                {matching ? "Comparing..." : "Analyze JD Match"}
              </button>
            </div>
            <textarea
              rows={3}
              required
              minLength={20}
              className="cc-input"
              value={matchJD}
              onChange={(e) => setMatchJD(e.target.value)}
              placeholder="Paste the full job description here to compute transparent skill overlap and eligibility notes..."
            />
          </form>

          {matchResult && (
            <div className="rounded-2xl border border-accent-cyan/30 bg-charcoal-900/80 p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-white">{matchResult.target_title}</h3>
                <span className="text-2xl font-extrabold text-accent-green">{matchResult.match_percentage}% Match</span>
              </div>
              <p className="text-xs text-slate-400">{matchResult.matching_criteria_explanation}</p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div>
                  <div className="font-semibold text-accent-green mb-1">Matching Skills</div>
                  <div className="flex flex-wrap gap-1.5">
                    {matchResult.matching_skills.map((s: string) => (
                      <span key={s} className="rounded bg-accent-green/15 px-2 py-0.5 text-emerald-200">{s}</span>
                    ))}
                  </div>
                </div>
                <div>
                  <div className="font-semibold text-accent-pink mb-1">Missing Skills</div>
                  <div className="flex flex-wrap gap-1.5">
                    {matchResult.missing_skills.map((s: string) => (
                      <span key={s} className="rounded bg-accent-pink/15 px-2 py-0.5 text-pink-200">{s}</span>
                    ))}
                  </div>
                </div>
              </div>
              <div className="text-xs text-slate-300">
                <strong>Eligibility Observation:</strong> {matchResult.eligibility_observations}
              </div>
            </div>
          )}
        </div>

        {/* Listings */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {jobs.map((job) => (
            <div key={job.id} className="cc-card p-5 flex flex-col justify-between gap-4">
              <div className="space-y-2.5">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2 mb-1">
                      <span className="rounded-full bg-charcoal-900 border border-charcoal-600 px-2.5 py-0.5 text-[11px] text-accent-cyan uppercase">
                        {job.job_type}
                      </span>
                      {job.is_demo && (
                        <span className="rounded-full bg-accent-yellow/15 border border-accent-yellow/40 px-2.5 py-0.5 text-[11px] text-accent-yellow">
                          Demo Sample Data
                        </span>
                      )}
                    </div>
                    <h3 className="text-base font-bold text-white">{job.title}</h3>
                    <p className="text-xs text-slate-300">
                      {job.company} • {job.location}
                    </p>
                  </div>
                  <span className="text-sm font-bold text-accent-green shrink-0">
                    {job.personalized_match_pct}% fit
                  </span>
                </div>

                <p className="text-xs text-slate-400 line-clamp-3">{job.description}</p>

                <div className="flex flex-wrap gap-1.5">
                  {job.required_skills.slice(0, 6).map((s: string) => (
                    <span
                      key={s}
                      className="rounded-md bg-charcoal-900 border border-charcoal-700 px-2 py-0.5 text-[11px] text-slate-300"
                    >
                      {s}
                    </span>
                  ))}
                </div>

                <div className="text-[11px] text-slate-400 space-y-0.5">
                  <div><strong>Eligibility:</strong> {job.eligibility}</div>
                  <div><strong>Source:</strong> {job.source}</div>
                  {job.published_at && (
                    <div><strong>Published:</strong> {new Date(job.published_at).toLocaleDateString()}</div>
                  )}
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-charcoal-700">
                <div className="flex gap-2">
                  <button onClick={() => toggleSave(job.id)} className="cc-btn-secondary text-xs py-1.5 px-3">
                    <Bookmark className={`h-3.5 w-3.5 ${job.is_saved ? "fill-accent-yellow text-accent-yellow" : ""}`} />
                    {job.is_saved ? "Saved" : "Save"}
                  </button>
                  <button onClick={() => addToTracker(job)} className="cc-btn-secondary text-xs py-1.5 px-3">
                    <Briefcase className="h-3.5 w-3.5 text-accent-cyan" /> Track
                  </button>
                </div>
                <a
                  href={job.application_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-semibold text-accent-cyan hover:underline"
                >
                  Apply Link <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
