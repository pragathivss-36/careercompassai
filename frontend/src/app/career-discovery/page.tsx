"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { BookOpen, Compass, ExternalLink, Sparkles } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function CareerDiscoveryPage() {
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [catalog, setCatalog] = useState<any[]>([]);
  const [selectedCat, setSelectedCat] = useState("All");
  const [focusInterests, setFocusInterests] = useState("");
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<any[]>("/api/career/recommendations").then(setRecommendations).catch(() => {});
    apiFetch<{ categories: string[]; careers: any[] }>("/api/career/catalog")
      .then((res) => {
        setCategories(["All", ...res.categories]);
        setCatalog(res.careers);
      })
      .catch(() => {});
  }, []);

  async function handleGenerate() {
    setGenerating(true);
    setError("");
    try {
      const interestsArr = focusInterests
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await apiFetch<any[]>("/api/career/recommendations/generate", {
        method: "POST",
        body: JSON.stringify({
          focus_interests: interestsArr.length ? interestsArr : null,
          preferred_category: selectedCat === "All" ? null : selectedCat,
        }),
      });
      setRecommendations(res);
    } catch (err: any) {
      setError(err.message || "Failed to generate recommendations.");
    } finally {
      setGenerating(false);
    }
  }

  const filteredCatalog =
    selectedCat === "All" ? catalog : catalog.filter((c) => c.category === selectedCat);

  return (
    <AppShell
      title="Intelligent Career Discovery"
      subtitle="Personalized AI career matching plus independent exploration across 9+ technology & analytics domains."
    >
      <div className="space-y-8">
        {/* Generator Controls */}
        <div className="cc-card p-6">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
            <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">
                  Optional Focus Interests (comma-separated)
                </label>
                <input
                  className="cc-input"
                  value={focusInterests}
                  onChange={(e) => setFocusInterests(e.target.value)}
                  placeholder="e.g. Generative AI, Cybersecurity, Cloud"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Filter Category</label>
                <select
                  className="cc-input"
                  value={selectedCat}
                  onChange={(e) => setSelectedCat(e.target.value)}
                >
                  {categories.map((cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <button onClick={handleGenerate} disabled={generating} className="cc-btn-primary px-6 py-3 shrink-0">
              <Sparkles className="h-4 w-4" />
              {generating ? "Analyzing Profile & Skills..." : "Generate AI Recommendations"}
            </button>
          </div>
          {error && <p className="text-sm text-rose-300 mt-3">{error}</p>}
        </div>

        {/* Personalized Recommendations */}
        <section>
          <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
            <Compass className="h-5 w-5 text-accent-cyan" /> Personalized Recommendations
          </h2>
          {recommendations.length === 0 ? (
            <div className="cc-card p-8 text-center text-slate-400 text-sm">
              Click &ldquo;Generate AI Recommendations&rdquo; above to get explainable career paths matched to your skills and academics.
            </div>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {recommendations.map((rec) => (
                <div key={rec.id} className="cc-card p-6 space-y-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <span className="inline-block rounded-full bg-accent-cyan/15 text-accent-cyan px-2.5 py-0.5 text-xs font-medium mb-2">
                        {rec.category}
                      </span>
                      <h3 className="text-lg font-bold text-white">{rec.career_title}</h3>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="text-xl font-extrabold text-accent-green">{rec.match_score}%</div>
                      <div className="text-[11px] text-slate-400">Profile Fit</div>
                    </div>
                  </div>

                  <p className="text-sm text-slate-300">{rec.description}</p>

                  <div className="rounded-xl bg-charcoal-900/80 border border-charcoal-700 p-3.5 text-xs text-slate-200">
                    <span className="font-semibold text-accent-yellow">Why recommended: </span>
                    {rec.recommendation_reason}
                  </div>

                  <div>
                    <div className="text-xs font-semibold text-slate-300 mb-1.5">Required Skills</div>
                    <div className="flex flex-wrap gap-1.5">
                      {(rec.required_skills || []).map((s: string) => {
                        const isMissing = (rec.missing_skills || []).includes(s);
                        return (
                          <span
                            key={s}
                            className={`rounded-lg px-2.5 py-1 text-xs font-medium border ${
                              isMissing
                                ? "border-accent-pink/40 bg-accent-pink/10 text-pink-200"
                                : "border-accent-green/40 bg-accent-green/10 text-emerald-200"
                            }`}
                          >
                            {s} {isMissing ? "(Acquire)" : "✓"}
                          </span>
                        );
                      })}
                    </div>
                  </div>

                  <div className="text-xs text-slate-400">
                    <strong className="text-slate-200">Qualifications:</strong> {rec.educational_requirements}
                  </div>

                  <div>
                    <div className="text-xs font-semibold text-slate-300 mb-1">Recommended Projects</div>
                    <ul className="list-disc list-inside text-xs text-slate-400 space-y-1">
                      {(rec.recommended_projects || []).map((p: string, i: number) => (
                        <li key={i}>{p}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-charcoal-700">
                    <div className="flex flex-wrap gap-2">
                      {(rec.learning_resources || []).slice(0, 2).map((res: any, i: number) => (
                        <a
                          key={i}
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-xs text-accent-cyan hover:underline"
                        >
                          <BookOpen className="h-3 w-3" /> {res.title} <ExternalLink className="h-3 w-3" />
                        </a>
                      ))}
                    </div>
                    <Link
                      href={`/roadmap?role=${encodeURIComponent(rec.career_title)}`}
                      className="text-xs font-semibold text-accent-yellow hover:underline"
                    >
                      Build Roadmap →
                    </Link>
                  </div>
                  <div className="text-[11px] text-slate-500">
                    Source: {rec.ai_model_used} • {rec.esco_onet_reference}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Independent Catalog Explorer */}
        <section>
          <h2 className="text-lg font-bold text-white mb-4">Explore All Career Paths Independently</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredCatalog.map((item) => (
              <div key={item.career_title} className="cc-card p-5 flex flex-col justify-between gap-4">
                <div>
                  <span className="text-xs text-accent-pink font-medium">{item.category}</span>
                  <h3 className="text-base font-bold text-white mt-1">{item.career_title}</h3>
                  <p className="text-xs text-slate-400 mt-2">{item.description}</p>
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {item.required_skills.slice(0, 6).map((s: string) => (
                      <span
                        key={s}
                        className="rounded-md bg-charcoal-900 border border-charcoal-700 px-2 py-0.5 text-[11px] text-slate-300"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="flex items-center justify-between pt-3 border-t border-charcoal-700 text-xs">
                  <Link
                    href={`/career-gap?role=${encodeURIComponent(item.career_title)}`}
                    className="text-accent-cyan hover:underline"
                  >
                    Check Skill Gap
                  </Link>
                  <Link
                    href={`/roadmap?role=${encodeURIComponent(item.career_title)}`}
                    className="text-accent-green hover:underline"
                  >
                    Create Roadmap →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </AppShell>
  );
}
