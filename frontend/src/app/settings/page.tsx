"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertTriangle, Save, Trash2 } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";

const splitComma = (val: string) =>
  val
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

export default function SettingsPage() {
  const router = useRouter();
  const { refreshUser, setUserState } = useAuth();
  const [form, setForm] = useState<any>(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    apiFetch<any>("/api/profile").then((p) => {
      setForm({
        full_name: p.full_name || "",
        phone_number: p.phone_number || "",
        college_university: p.college_university || "",
        degree: p.degree || "",
        department: p.department || "",
        graduation_year: p.graduation_year ? String(p.graduation_year) : "",
        current_academic_year: p.current_academic_year || "",
        cgpa: p.cgpa ? String(p.cgpa) : "",
        technical_skills: (p.technical_skills || []).join(", "),
        soft_skills: (p.soft_skills || []).join(", "),
        interests: (p.interests || []).join(", "),
        career_goals: p.career_goals || "",
        preferred_job_roles: (p.preferred_job_roles || []).join(", "),
        preferred_job_locations: (p.preferred_job_locations || []).join(", "),
        experience_level: p.experience_level || "Fresher / Student",
        github_username: p.github_username || "",
        linkedin_url: p.linkedin_url || "",
        weekly_learning_hours: String(p.weekly_learning_hours || 10),
        preferred_language: p.preferred_language || "en",
      });
    });
  }, []);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMsg("");
    try {
      await apiFetch("/api/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: form.full_name,
          phone_number: form.phone_number || null,
          college_university: form.college_university || null,
          degree: form.degree || null,
          department: form.department || null,
          graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
          current_academic_year: form.current_academic_year || null,
          cgpa: form.cgpa ? Number(form.cgpa) : null,
          technical_skills: splitComma(form.technical_skills),
          soft_skills: splitComma(form.soft_skills),
          interests: splitComma(form.interests),
          career_goals: form.career_goals || null,
          preferred_job_roles: splitComma(form.preferred_job_roles),
          preferred_job_locations: splitComma(form.preferred_job_locations),
          experience_level: form.experience_level,
          github_username: form.github_username || null,
          linkedin_url: form.linkedin_url || null,
          weekly_learning_hours: Number(form.weekly_learning_hours) || 10,
          preferred_language: form.preferred_language,
        }),
      });
      await refreshUser();
      setMsg("Profile and preferences updated successfully.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteAccount() {
    await apiFetch("/api/auth/account", { method: "DELETE" });
    setUserState(null, null);
    router.push("/");
  }

  return (
    <AppShell
      title="Profile & Settings"
      subtitle="Update your academic profile, career goals, multilingual AI preference, or manage data privacy."
    >
      {!form ? (
        <div className="cc-card p-8 text-slate-400">Loading settings...</div>
      ) : (
        <div className="space-y-8">
          <form onSubmit={handleSave} className="cc-card p-6 sm:p-8 space-y-5">
            {msg && (
              <div className="rounded-xl border border-accent-green/40 bg-accent-green/10 p-3 text-sm text-emerald-200">
                {msg}
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-slate-300 mb-1">Full Name</label>
                <input className="cc-input" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Phone Number</label>
                <input className="cc-input" value={form.phone_number} onChange={(e) => setForm({ ...form, phone_number: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">College / University</label>
                <input className="cc-input" value={form.college_university} onChange={(e) => setForm({ ...form, college_university: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Degree &amp; Department</label>
                <div className="grid grid-cols-2 gap-2">
                  <input className="cc-input" placeholder="Degree" value={form.degree} onChange={(e) => setForm({ ...form, degree: e.target.value })} />
                  <input className="cc-input" placeholder="Department" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} />
                </div>
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Technical Skills</label>
                <input className="cc-input" value={form.technical_skills} onChange={(e) => setForm({ ...form, technical_skills: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Soft Skills</label>
                <input className="cc-input" value={form.soft_skills} onChange={(e) => setForm({ ...form, soft_skills: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Preferred Job Roles</label>
                <input className="cc-input" value={form.preferred_job_roles} onChange={(e) => setForm({ ...form, preferred_job_roles: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">Preferred Job Locations</label>
                <input className="cc-input" value={form.preferred_job_locations} onChange={(e) => setForm({ ...form, preferred_job_locations: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">GitHub Username</label>
                <input className="cc-input" value={form.github_username} onChange={(e) => setForm({ ...form, github_username: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs text-slate-300 mb-1">AI Mentor Language (Multilingual)</label>
                <select className="cc-input" value={form.preferred_language} onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}>
                  <option value="en">English</option>
                  <option value="hi">Hindi (हिन्दी)</option>
                  <option value="te">Telugu (తెలుగు)</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-300 mb-1">Career Goals</label>
              <textarea rows={3} className="cc-input" value={form.career_goals} onChange={(e) => setForm({ ...form, career_goals: e.target.value })} />
            </div>

            <button type="submit" disabled={saving} className="cc-btn-primary">
              <Save className="h-4 w-4" /> {saving ? "Saving..." : "Save Profile Changes"}
            </button>
          </form>

          {/* Privacy & Account Deletion */}
          <div className="cc-card p-6 border-rose-500/30 space-y-3">
            <h2 className="text-base font-bold text-rose-300 flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" /> Data Privacy &amp; Account Deletion
            </h2>
            <p className="text-xs text-slate-400">
              Deleting your account permanently removes your profile, uploaded resume files, chat history, roadmaps, and applications.
            </p>
            {!confirmDelete ? (
              <button onClick={() => setConfirmDelete(true)} className="cc-btn-secondary border-rose-500/40 text-rose-300 text-xs">
                <Trash2 className="h-4 w-4" /> Delete My Account
              </button>
            ) : (
              <div className="flex items-center gap-3">
                <button onClick={handleDeleteAccount} className="rounded-xl bg-rose-600 px-4 py-2 text-xs font-bold text-white hover:bg-rose-500">
                  Confirm Permanent Account Deletion
                </button>
                <button onClick={() => setConfirmDelete(false)} className="cc-btn-secondary text-xs">
                  Cancel
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </AppShell>
  );
}
