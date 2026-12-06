"use client";

import React, { useEffect, useState } from "react";
import { Download, FileText, ShieldAlert, Trash2, Upload } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function ResumeAnalyzerPage() {
  const [resumes, setResumes] = useState<any[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState<number | null>(null);
  const [analyses, setAnalyses] = useState<any[]>([]);
  const [targetRole, setTargetRole] = useState("Data Scientist");
  const [targetJD, setTargetJD] = useState("");
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState("");

  async function loadResumes() {
    const list = await apiFetch<any[]>("/api/resumes");
    setResumes(list);
    if (list.length > 0 && !selectedResumeId) {
      setSelectedResumeId(list[0].id);
    }
  }

  useEffect(() => {
    loadResumes().catch(() => {});
  }, []);

  useEffect(() => {
    if (!selectedResumeId) {
      setAnalyses([]);
      return;
    }
    apiFetch<any[]>(`/api/resumes/${selectedResumeId}/analyses`)
      .then(setAnalyses)
      .catch(() => setAnalyses([]));
  }, [selectedResumeId]);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const uploaded = await apiFetch<any>("/api/resumes/upload", {
        method: "POST",
        body: formData,
      });
      await loadResumes();
      setSelectedResumeId(uploaded.id);
    } catch (err: any) {
      setError(err.message || "Resume upload failed.");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  }

  async function handleAnalyze() {
    if (!selectedResumeId) return;
    setError("");
    setAnalyzing(true);
    try {
      const res = await apiFetch<any>("/api/resumes/analyze", {
        method: "POST",
        body: JSON.stringify({
          resume_id: selectedResumeId,
          target_role: targetRole || null,
          target_job_description: targetJD || null,
        }),
      });
      setAnalyses((prev) => [res, ...prev]);
    } catch (err: any) {
      setError(err.message || "Analysis failed.");
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleDelete(id: number) {
    try {
      await apiFetch(`/api/resumes/${id}`, { method: "DELETE" });
      const remaining = resumes.filter((r) => r.id !== id);
      setResumes(remaining);
      setSelectedResumeId(remaining[0]?.id || null);
    } catch (err: any) {
      setError(err.message || "Delete failed.");
    }
  }

  const activeResume = resumes.find((r) => r.id === selectedResumeId);
  const latestAnalysis = analyses[0];

  const breakdownChart = latestAnalysis
    ? Object.entries(latestAnalysis.ats_breakdown || {}).map(([key, val]: [string, any]) => ({
        metric: key.replace(/_/g, " "),
        score: val.score,
        max: val.max,
      }))
    : [];

  return (
    <AppShell
      title="AI Resume & ATS Analyzer"
      subtitle="Upload PDF or DOCX resumes for NVIDIA Nemotron review, transparent ATS guidance, and factual DOCX export."
    >
      <div className="space-y-6">
        {error && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-sm text-rose-200">
            {error}
          </div>
        )}

        {/* Upload + Target Role Panel */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="cc-card p-6 space-y-4">
            <h2 className="text-base font-bold text-white">1. Upload Resume (PDF / DOCX)</h2>
            <label className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-charcoal-600 hover:border-accent-cyan bg-charcoal-900/60 p-6 cursor-pointer transition text-center">
              <Upload className="h-7 w-7 text-accent-cyan mb-2" />
              <span className="text-sm font-medium text-slate-200">
                {uploading ? "Extracting & parsing..." : "Click to choose PDF or DOCX"}
              </span>
              <span className="text-xs text-slate-500 mt-1">Stored privately; never exposed via public URLs</span>
              <input type="file" accept=".pdf,.docx" className="hidden" onChange={handleUpload} disabled={uploading} />
            </label>

            <div className="space-y-2">
              <div className="text-xs font-semibold text-slate-400">Your Uploaded Resumes</div>
              {resumes.length === 0 ? (
                <p className="text-xs text-slate-500">No resumes uploaded yet.</p>
              ) : (
                resumes.map((r) => (
                  <div
                    key={r.id}
                    className={`flex items-center justify-between rounded-xl border p-3 text-xs cursor-pointer transition ${
                      r.id === selectedResumeId
                        ? "border-accent-cyan bg-accent-cyan/10 text-white"
                        : "border-charcoal-700 bg-charcoal-900/60 text-slate-300"
                    }`}
                    onClick={() => setSelectedResumeId(r.id)}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <FileText className="h-4 w-4 text-accent-pink shrink-0" />
                      <span className="truncate font-medium">{r.original_filename}</span>
                    </div>
                    <button
                      aria-label="Delete resume"
                      onClick={(ev) => {
                        ev.stopPropagation();
                        handleDelete(r.id);
                      }}
                      className="text-slate-400 hover:text-rose-400 p-1"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="cc-card p-6 lg:col-span-2 space-y-4">
            <h2 className="text-base font-bold text-white">2. Target Role &amp; Job Description Comparison</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Target Job Role</label>
                <input
                  className="cc-input"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  placeholder="e.g. Data Scientist, Full-Stack Developer"
                />
              </div>
              <div className="flex items-end">
                <button
                  onClick={handleAnalyze}
                  disabled={!selectedResumeId || analyzing}
                  className="cc-btn-primary w-full py-2.5"
                >
                  {analyzing ? "Running AI + ATS Analysis..." : "Analyze Resume Now"}
                </button>
              </div>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Optional Job Description (for missing keyword detection)
              </label>
              <textarea
                rows={4}
                className="cc-input"
                value={targetJD}
                onChange={(e) => setTargetJD(e.target.value)}
                placeholder="Paste the job description here to compare keywords and required skills..."
              />
            </div>

            {activeResume && (
              <div className="rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-4 text-xs text-slate-300 space-y-1">
                <div className="font-semibold text-white">Extracted Sections Preview:</div>
                <div>
                  Email: {activeResume.parsed_sections?.personal_details?.email || "Not detected"} • Words:{" "}
                  {activeResume.parsed_sections?.word_count || 0} • Technical Skills:{" "}
                  {(activeResume.parsed_sections?.technical_skills || []).join(", ") || "None detected"}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Analysis Results */}
        {latestAnalysis && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="cc-card p-6 flex flex-col justify-between">
                <div>
                  <div className="text-xs font-medium text-slate-400">Transparent ATS Guidance Score</div>
                  <div className="mt-2 flex items-baseline gap-2">
                    <span className="text-5xl font-extrabold text-accent-cyan">{latestAnalysis.ats_score}</span>
                    <span className="text-slate-400 text-lg">/ 100</span>
                  </div>
                  <p className="mt-3 text-xs text-slate-400 leading-relaxed">{latestAnalysis.score_methodology}</p>
                </div>

                <div className="mt-5 pt-4 border-t border-charcoal-700 space-y-2">
                  <a
                    href={`/api/resumes/analyses/${latestAnalysis.id}/download`}
                    className="cc-btn-secondary w-full text-xs"
                  >
                    <Download className="h-4 w-4 text-accent-green" /> Download Factual Improved Resume (.docx)
                  </a>
                  <p className="text-[11px] text-slate-500">
                    Preserves factual accuracy only—never invents skills or experience.
                  </p>
                </div>
              </div>

              <div className="cc-card p-6 lg:col-span-2">
                <h3 className="text-base font-bold text-white mb-4">ATS Dimension Breakdown</h3>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={breakdownChart} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#252c3d" />
                      <XAxis type="number" domain={[0, 25]} stroke="#94a3b8" fontSize={12} />
                      <YAxis dataKey="metric" type="category" width={130} stroke="#cbd5e1" fontSize={11} />
                      <Tooltip
                        contentStyle={{ backgroundColor: "#141823", borderColor: "#2b3346", color: "#f8fafc" }}
                      />
                      <Bar dataKey="score" fill="#f43f8e" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            <div className="cc-card p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-base font-bold text-white">AI Summary &amp; Diagnostic Feedback</h3>
                <span className="text-xs text-slate-400">Model: {latestAnalysis.ai_model_used}</span>
              </div>
              <p className="text-sm text-slate-200">{latestAnalysis.summary}</p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5 pt-2">
                <div className="rounded-xl bg-charcoal-900/80 border border-accent-green/30 p-4">
                  <h4 className="text-xs font-bold uppercase tracking-wide text-accent-green mb-2">Strengths</h4>
                  <ul className="list-disc list-inside text-xs text-slate-300 space-y-1.5">
                    {latestAnalysis.strengths.map((s: string, i: number) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-xl bg-charcoal-900/80 border border-accent-pink/30 p-4">
                  <h4 className="text-xs font-bold uppercase tracking-wide text-accent-pink mb-2">
                    Weaknesses &amp; Missing Sections
                  </h4>
                  <ul className="list-disc list-inside text-xs text-slate-300 space-y-1.5">
                    {latestAnalysis.weaknesses.map((w: string, i: number) => (
                      <li key={i}>{w}</li>
                    ))}
                    {latestAnalysis.missing_sections.length > 0 && (
                      <li className="text-accent-yellow">
                        Missing sections: {latestAnalysis.missing_sections.join(", ")}
                      </li>
                    )}
                  </ul>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <h4 className="text-xs font-bold text-slate-300 mb-2">Missing Keywords vs Target Role/JD</h4>
                  <div className="flex flex-wrap gap-1.5">
                    {latestAnalysis.missing_keywords.length === 0 ? (
                      <span className="text-xs text-slate-400">No major keyword gaps detected.</span>
                    ) : (
                      latestAnalysis.missing_keywords.map((kw: string) => (
                        <span
                          key={kw}
                          className="rounded-lg border border-accent-yellow/40 bg-accent-yellow/10 px-2.5 py-1 text-xs text-yellow-200"
                        >
                          {kw}
                        </span>
                      ))
                    )}
                  </div>
                </div>
                <div>
                  <h4 className="text-xs font-bold text-slate-300 mb-2">Actionable Recommendations</h4>
                  <ul className="list-disc list-inside text-xs text-slate-300 space-y-1">
                    {latestAnalysis.improvement_recommendations.map((rec: string, i: number) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="rounded-xl border border-charcoal-700 bg-charcoal-900/60 p-3 text-xs text-slate-400 flex items-start gap-2">
                <ShieldAlert className="h-4 w-4 text-accent-yellow shrink-0 mt-0.5" />
                <span>{latestAnalysis.ats_compatibility_notes}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
