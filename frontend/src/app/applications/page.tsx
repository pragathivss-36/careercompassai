"use client";

import React, { useEffect, useState } from "react";
import { BellPlus, Plus, Trash2 } from "lucide-react";
import AppShell from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

const STATUSES = ["Saved", "Applied", "Assessment", "Interview", "Selected", "Rejected"];

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<any[]>([]);
  const [summary, setSummary] = useState<Record<string, number>>({});
  const [alerts, setAlerts] = useState<any[]>([]);
  const [emailConfigured, setEmailConfigured] = useState(false);

  const [company, setCompany] = useState("");
  const [position, setPosition] = useState("");
  const [location, setLocation] = useState("");
  const [appDate, setAppDate] = useState(new Date().toISOString().slice(0, 10));
  const [status, setStatus] = useState("Applied");
  const [jobUrl, setJobUrl] = useState("");
  const [notes, setNotes] = useState("");

  const [alertTitle, setAlertTitle] = useState("");
  const [alertRoles, setAlertRoles] = useState("");
  const [alertLocations, setAlertLocations] = useState("");
  const [alertMsg, setAlertMsg] = useState("");

  async function loadAll() {
    const [appsRes, alertsRes] = await Promise.all([
      apiFetch<any>("/api/applications"),
      apiFetch<any>("/api/applications/alerts"),
    ]);
    setApplications(appsRes.applications);
    setSummary(appsRes.summary);
    setAlerts(alertsRes.alerts);
    setEmailConfigured(alertsRes.email_provider_configured);
  }

  useEffect(() => {
    loadAll().catch(() => {});
  }, []);

  async function handleAddApp(e: React.FormEvent) {
    e.preventDefault();
    await apiFetch("/api/applications", {
      method: "POST",
      body: JSON.stringify({
        company,
        position,
        location: location || null,
        application_date: appDate,
        status,
        job_url: jobUrl || null,
        notes: notes || null,
      }),
    });
    setCompany("");
    setPosition("");
    setLocation("");
    setJobUrl("");
    setNotes("");
    await loadAll();
  }

  async function handleStatusChange(id: number, newStatus: string) {
    await apiFetch(`/api/applications/${id}`, {
      method: "PUT",
      body: JSON.stringify({ status: newStatus }),
    });
    await loadAll();
  }

  async function handleDeleteApp(id: number) {
    await apiFetch(`/api/applications/${id}`, { method: "DELETE" });
    await loadAll();
  }

  async function handleCreateAlert(e: React.FormEvent) {
    e.preventDefault();
    const res = await apiFetch<any>("/api/applications/alerts", {
      method: "POST",
      body: JSON.stringify({
        title: alertTitle,
        preferred_roles: alertRoles.split(",").map((s) => s.trim()).filter(Boolean),
        preferred_locations: alertLocations.split(",").map((s) => s.trim()).filter(Boolean),
        required_skills: [],
      }),
    });
    setAlertMsg(`Alert created (${res.matched_count} current job matches found — check Notifications).`);
    setAlertTitle("");
    setAlertRoles("");
    setAlertLocations("");
    await loadAll();
  }

  async function handleDeleteAlert(id: number) {
    await apiFetch(`/api/applications/alerts/${id}`, { method: "DELETE" });
    await loadAll();
  }

  return (
    <AppShell
      title="Application Tracker & Job Alerts"
      subtitle="Track every job application stage and configure in-app job alerts."
    >
      <div className="space-y-8">
        {/* Status Summary Pills */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          {STATUSES.map((st) => (
            <div key={st} className="cc-card p-4 text-center">
              <div className="text-2xl font-extrabold text-white">{summary[st] || 0}</div>
              <div className="text-xs text-slate-400 mt-1">{st}</div>
            </div>
          ))}
        </div>

        {/* Add Application Form */}
        <form onSubmit={handleAddApp} className="cc-card p-6 space-y-4">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Plus className="h-4 w-4 text-accent-cyan" /> Add Job Application
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <input className="cc-input" required placeholder="Company Name" value={company} onChange={(e) => setCompany(e.target.value)} />
            <input className="cc-input" required placeholder="Position / Role" value={position} onChange={(e) => setPosition(e.target.value)} />
            <input className="cc-input" placeholder="Location" value={location} onChange={(e) => setLocation(e.target.value)} />
            <input type="date" className="cc-input" required value={appDate} onChange={(e) => setAppDate(e.target.value)} />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <select className="cc-input" value={status} onChange={(e) => setStatus(e.target.value)}>
              {STATUSES.map((st) => (
                <option key={st}>{st}</option>
              ))}
            </select>
            <input className="cc-input" placeholder="Job Posting URL (optional)" value={jobUrl} onChange={(e) => setJobUrl(e.target.value)} />
            <input className="cc-input" placeholder="Notes (e.g. Referral / OA link)" value={notes} onChange={(e) => setNotes(e.target.value)} />
          </div>
          <button type="submit" className="cc-btn-primary">Save Application</button>
        </form>

        {/* Applications Table */}
        <div className="cc-card p-6 overflow-x-auto">
          <h2 className="text-base font-bold text-white mb-4">Your Applications</h2>
          {applications.length === 0 ? (
            <p className="text-sm text-slate-400">No applications tracked yet.</p>
          ) : (
            <table className="w-full text-left text-xs sm:text-sm">
              <thead>
                <tr className="border-b border-charcoal-700 text-slate-400">
                  <th className="py-2.5 pr-4">Company</th>
                  <th className="py-2.5 pr-4">Position</th>
                  <th className="py-2.5 pr-4">Date</th>
                  <th className="py-2.5 pr-4">Status</th>
                  <th className="py-2.5 pr-4">Notes</th>
                  <th className="py-2.5">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-charcoal-800">
                {applications.map((app) => (
                  <tr key={app.id}>
                    <td className="py-3 pr-4 font-semibold text-white">{app.company}</td>
                    <td className="py-3 pr-4 text-slate-200">{app.position}</td>
                    <td className="py-3 pr-4 text-slate-400">{app.application_date}</td>
                    <td className="py-3 pr-4">
                      <select
                        className="cc-input py-1 px-2 text-xs w-32"
                        value={app.status}
                        onChange={(e) => handleStatusChange(app.id, e.target.value)}
                      >
                        {STATUSES.map((st) => (
                          <option key={st}>{st}</option>
                        ))}
                      </select>
                    </td>
                    <td className="py-3 pr-4 text-slate-400 max-w-xs truncate">{app.notes || "—"}</td>
                    <td className="py-3">
                      <button
                        aria-label="Delete application"
                        onClick={() => handleDeleteApp(app.id)}
                        className="text-slate-400 hover:text-rose-400"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Job Alerts */}
        <div className="cc-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <BellPlus className="h-4 w-4 text-accent-yellow" /> In-App Job Alerts
            </h2>
            <span className="text-xs text-slate-400">
              Email alerts: {emailConfigured ? "SMTP Configured" : "In-App Only (Configure SMTP in .env for email)"}
            </span>
          </div>
          {alertMsg && <div className="text-xs text-accent-green">{alertMsg}</div>}
          <form onSubmit={handleCreateAlert} className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <input className="cc-input" required placeholder="Alert Name (e.g. AI Internships)" value={alertTitle} onChange={(e) => setAlertTitle(e.target.value)} />
            <input className="cc-input" placeholder="Roles (comma-separated)" value={alertRoles} onChange={(e) => setAlertRoles(e.target.value)} />
            <input className="cc-input" placeholder="Locations (comma-separated)" value={alertLocations} onChange={(e) => setAlertLocations(e.target.value)} />
            <button type="submit" className="cc-btn-secondary">Create Job Alert</button>
          </form>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {alerts.map((al) => (
              <div key={al.id} className="rounded-xl border border-charcoal-700 bg-charcoal-900/70 p-3 flex items-center justify-between text-xs">
                <div>
                  <div className="font-semibold text-white">{al.title}</div>
                  <div className="text-slate-400 mt-0.5">
                    Roles: {(al.preferred_roles || []).join(", ") || "Any"} • Loc: {(al.preferred_locations || []).join(", ") || "Any"}
                  </div>
                </div>
                <button onClick={() => handleDeleteAlert(al.id)} className="text-slate-500 hover:text-rose-400">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
