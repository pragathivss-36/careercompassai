"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";

const splitComma = (val: string) =>
  val
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

export default function OnboardingPage() {
  const router = useRouter();
  const { refreshUser } = useAuth();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    full_name: "",
    phone_number: "",
    college_university: "Narayana Engineering College, Nellore",
    degree: "B.Tech",
    department: "Computer Science & Engineering",
    graduation_year: "2026",
    current_academic_year: "Final Year",
    cgpa: "",
    technical_skills: "Python, SQL, React, Git",
    soft_skills: "Communication, Teamwork, Problem Solving",
    interests: "Artificial Intelligence, Data Science, Full-Stack Web",
    career_goals: "",
    preferred_job_roles: "Data Scientist, AI Engineer",
    preferred_job_locations: "Hyderabad, Bengaluru, Remote",
    experience_level: "Fresher / Student",
    weekly_learning_hours: "12",
  });

  useEffect(() => {
    apiFetch<any>("/api/profile")
      .then((p) => {
        setForm({
          full_name: p.full_name || "",
          phone_number: p.phone_number || "",
          college_university: p.college_university || "Narayana Engineering College, Nellore",
          degree: p.degree || "B.Tech",
          department: p.department || "Computer Science & Engineering",
          graduation_year: p.graduation_year ? String(p.graduation_year) : "2026",
          current_academic_year: p.current_academic_year || "Final Year",
          cgpa: p.cgpa ? String(p.cgpa) : "",
          technical_skills: (p.technical_skills || []).join(", ") || "Python, SQL, React, Git",
          soft_skills: (p.soft_skills || []).join(", ") || "Communication, Teamwork, Problem Solving",
          interests: (p.interests || []).join(", ") || "Artificial Intelligence, Data Science",
          career_goals: p.career_goals || "",
          preferred_job_roles: (p.preferred_job_roles || []).join(", ") || "Data Scientist, Software Engineer",
          preferred_job_locations: (p.preferred_job_locations || []).join(", ") || "Hyderabad, Bengaluru, Remote",
          experience_level: p.experience_level || "Fresher / Student",
          weekly_learning_hours: String(p.weekly_learning_hours || 12),
        });
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await apiFetch("/api/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: form.full_name,
          phone_number: form.phone_number || null,
          college_university: form.college_university,
          degree: form.degree,
          department: form.department,
          graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
          current_academic_year: form.current_academic_year,
          cgpa: form.cgpa ? Number(form.cgpa) : null,
          technical_skills: splitComma(form.technical_skills),
          soft_skills: splitComma(form.soft_skills),
          interests: splitComma(form.interests),
          career_goals: form.career_goals,
          preferred_job_roles: splitComma(form.preferred_job_roles),
          preferred_job_locations: splitComma(form.preferred_job_locations),
          experience_level: form.experience_level,
          weekly_learning_hours: Number(form.weekly_learning_hours) || 10,
          complete_onboarding: true,
        }),
      });
      await refreshUser();
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Failed to save onboarding profile.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <AppShell
      title="Welcome! Complete Your Career Onboarding"
      subtitle="Personalize CareerCompass AI with your academic profile, skills, and target roles."
    >
      {loading ? (
        <div className="cc-card p-8 text-slate-400">Loading your profile...</div>
      ) : (
        <form onSubmit={handleSubmit} className="cc-card p-6 sm:p-8 space-y-6">
          {error && (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-sm text-rose-200">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Full Name</label>
              <input
                className="cc-input"
                required
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Phone Number</label>
              <input
                className="cc-input"
                value={form.phone_number}
                onChange={(e) => setForm({ ...form, phone_number: e.target.value })}
                placeholder="+91 98765 43210"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">College / University</label>
              <input
                className="cc-input"
                value={form.college_university}
                onChange={(e) => setForm({ ...form, college_university: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Degree</label>
              <input
                className="cc-input"
                value={form.degree}
                onChange={(e) => setForm({ ...form, degree: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Department</label>
              <input
                className="cc-input"
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Grad Year</label>
                <input
                  type="number"
                  className="cc-input"
                  value={form.graduation_year}
                  onChange={(e) => setForm({ ...form, graduation_year: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Current Year</label>
                <input
                  className="cc-input"
                  value={form.current_academic_year}
                  onChange={(e) => setForm({ ...form, current_academic_year: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">CGPA (Opt.)</label>
                <input
                  type="number"
                  step="0.01"
                  max="10"
                  min="0"
                  className="cc-input"
                  value={form.cgpa}
                  onChange={(e) => setForm({ ...form, cgpa: e.target.value })}
                  placeholder="8.6"
                />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Technical Skills (comma-separated)
              </label>
              <input
                className="cc-input"
                value={form.technical_skills}
                onChange={(e) => setForm({ ...form, technical_skills: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Soft Skills (comma-separated)
              </label>
              <input
                className="cc-input"
                value={form.soft_skills}
                onChange={(e) => setForm({ ...form, soft_skills: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Career Interests (comma-separated)
              </label>
              <input
                className="cc-input"
                value={form.interests}
                onChange={(e) => setForm({ ...form, interests: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Preferred Job Roles (comma-separated)
              </label>
              <input
                className="cc-input"
                value={form.preferred_job_roles}
                onChange={(e) => setForm({ ...form, preferred_job_roles: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Preferred Job Locations (comma-separated)
              </label>
              <input
                className="cc-input"
                value={form.preferred_job_locations}
                onChange={(e) => setForm({ ...form, preferred_job_locations: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Experience Level</label>
                <select
                  className="cc-input"
                  value={form.experience_level}
                  onChange={(e) => setForm({ ...form, experience_level: e.target.value })}
                >
                  <option>Fresher / Student</option>
                  <option>Intern</option>
                  <option>0-2 Years</option>
                  <option>2-5 Years</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Weekly Study Hours</label>
                <input
                  type="number"
                  min="2"
                  max="60"
                  className="cc-input"
                  value={form.weekly_learning_hours}
                  onChange={(e) => setForm({ ...form, weekly_learning_hours: e.target.value })}
                />
              </div>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Career Goals</label>
            <textarea
              rows={3}
              className="cc-input"
              value={form.career_goals}
              onChange={(e) => setForm({ ...form, career_goals: e.target.value })}
              placeholder="e.g. Secure an AI/Data Science internship in 2026 and transition to an ML Engineer role."
            />
          </div>

          <div className="flex justify-end gap-3">
            <button type="submit" disabled={saving} className="cc-btn-primary px-6 py-3">
              {saving ? "Saving Profile..." : "Save & Enter Dashboard"}
            </button>
          </div>
        </form>
      )}
    </AppShell>
  );
}
