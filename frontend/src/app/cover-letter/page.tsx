"use client";

import React, { useEffect, useState } from "react";
import { Copy, Download, FileText, Save, Trash2 } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function CoverLetterPage() {
  const [docs, setDocs] = useState<any[]>([]);
  const [activeDoc, setActiveDoc] = useState<any>(null);
  const [docType, setDocType] = useState("cover_letter");
  const [jobTitle, setJobTitle] = useState("Associate AI Engineer");
  const [company, setCompany] = useState("");
  const [jd, setJd] = useState("");
  const [tone, setTone] = useState("Professional");
  const [generating, setGenerating] = useState(false);

  const [editSubject, setEditSubject] = useState("");
  const [editContent, setEditContent] = useState("");
  const [copied, setCopied] = useState(false);

  async function loadDocs() {
    const list = await apiFetch<any[]>("/api/cover-letters");
    setDocs(list);
    if (list.length > 0 && !activeDoc) {
      selectDoc(list[0]);
    }
  }

  function selectDoc(d: any) {
    setActiveDoc(d);
    setEditSubject(d.subject_line || "");
    setEditContent(d.content || "");
  }

  useEffect(() => {
    loadDocs().catch(() => {});
  }, []);

  async function handleGenerate(e: React.FormEvent) {
    e.preventDefault();
    setGenerating(true);
    try {
      const created = await apiFetch<any>("/api/cover-letters/generate", {
        method: "POST",
        body: JSON.stringify({
          document_type: docType,
          target_job_title: jobTitle,
          company_name: company,
          job_description: jd || null,
          tone,
        }),
      });
      setDocs((prev) => [created, ...prev]);
      selectDoc(created);
    } finally {
      setGenerating(false);
    }
  }

  async function handleSaveEdit() {
    if (!activeDoc) return;
    await apiFetch(`/api/cover-letters/${activeDoc.id}`, {
      method: "PUT",
      body: JSON.stringify({ subject_line: editSubject, content: editContent }),
    });
    await loadDocs();
  }

  async function handleDelete(id: number) {
    await apiFetch(`/api/cover-letters/${id}`, { method: "DELETE" });
    const rest = docs.filter((d) => d.id !== id);
    setDocs(rest);
    if (rest[0]) selectDoc(rest[0]);
    else {
      setActiveDoc(null);
      setEditContent("");
    }
  }

  function handleCopy() {
    navigator.clipboard.writeText(editSubject ? `Subject: ${editSubject}\n\n${editContent}` : editContent);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  }

  return (
    <AppShell
      title="Cover Letter & Career Email Generator"
      subtitle="Draft factual cover letters, application emails, recruiter outreach, and follow-ups grounded in your profile."
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="space-y-5">
          <form onSubmit={handleGenerate} className="cc-card p-5 space-y-3.5">
            <h2 className="text-sm font-bold text-white">Generate New Document</h2>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Document Type</label>
              <select className="cc-input" value={docType} onChange={(e) => setDocType(e.target.value)}>
                <option value="cover_letter">Cover Letter</option>
                <option value="internship_email">Internship Application Email</option>
                <option value="job_application_email">Job Application Email</option>
                <option value="recruiter_outreach">Recruiter Outreach Message</option>
                <option value="follow_up_email">Follow-Up Email</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Target Job Title</label>
              <input className="cc-input" required value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Company Name</label>
              <input
                className="cc-input"
                required
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                placeholder="e.g. Zoho, Infosys, Startup"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Tone</label>
              <select className="cc-input" value={tone} onChange={(e) => setTone(e.target.value)}>
                <option>Professional</option>
                <option>Enthusiastic &amp; Concise</option>
                <option>Formal Academic</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">Job Description (Optional)</label>
              <textarea
                rows={3}
                className="cc-input"
                value={jd}
                onChange={(e) => setJd(e.target.value)}
                placeholder="Paste role details..."
              />
            </div>
            <button type="submit" disabled={generating} className="cc-btn-primary w-full">
              {generating ? "Drafting..." : "Generate Factual Draft"}
            </button>
          </form>

          <div className="cc-card p-4 space-y-2">
            <h3 className="text-xs font-bold uppercase text-slate-400">Saved Drafts</h3>
            {docs.map((d) => (
              <div
                key={d.id}
                onClick={() => selectDoc(d)}
                className={`flex items-center justify-between rounded-xl p-2.5 border text-xs cursor-pointer ${
                  activeDoc?.id === d.id
                    ? "border-accent-cyan bg-accent-cyan/10 text-white"
                    : "border-charcoal-700 bg-charcoal-900/50 text-slate-300"
                }`}
              >
                <div className="min-w-0">
                  <div className="font-semibold truncate">{d.target_job_title}</div>
                  <div className="text-[11px] text-slate-400 truncate">
                    {d.company_name} • {d.document_type.replace(/_/g, " ")}
                  </div>
                </div>
                <button
                  aria-label="Delete document"
                  onClick={(ev) => {
                    ev.stopPropagation();
                    handleDelete(d.id);
                  }}
                  className="text-slate-500 hover:text-rose-400 p-1"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="cc-card p-6 lg:col-span-2 flex flex-col justify-between space-y-4">
          {!activeDoc ? (
            <div className="h-full flex flex-col items-center justify-center text-slate-400 text-sm py-20">
              <FileText className="h-10 w-10 text-charcoal-600 mb-3" />
              <p>Generate a cover letter or outreach email to edit, copy, or download it here.</p>
            </div>
          ) : (
            <>
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs text-accent-cyan font-semibold">
                    Editable Draft • Model: {activeDoc.model_used}
                  </span>
                  <div className="flex gap-2">
                    <button onClick={handleCopy} className="cc-btn-secondary text-xs py-1.5 px-3">
                      <Copy className="h-3.5 w-3.5" /> {copied ? "Copied!" : "Copy"}
                    </button>
                    <a
                      href={`/api/cover-letters/${activeDoc.id}/download`}
                      className="cc-btn-secondary text-xs py-1.5 px-3"
                    >
                      <Download className="h-3.5 w-3.5" /> Download .txt
                    </a>
                    <button onClick={handleSaveEdit} className="cc-btn-primary text-xs py-1.5 px-3">
                      <Save className="h-3.5 w-3.5" /> Save Edits
                    </button>
                  </div>
                </div>

                <div>
                  <label className="block text-xs text-slate-400 mb-1">Subject Line</label>
                  <input className="cc-input" value={editSubject} onChange={(e) => setEditSubject(e.target.value)} />
                </div>

                <div>
                  <label className="block text-xs text-slate-400 mb-1">Body Content</label>
                  <textarea
                    rows={16}
                    className="cc-input font-sans leading-relaxed"
                    value={editContent}
                    onChange={(e) => setEditContent(e.target.value)}
                  />
                </div>
              </div>
              <p className="text-[11px] text-slate-500">
                Responsible AI Notice: Drafts use only facts present in your profile/resume—never fabricated credentials.
              </p>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
