"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Compass, KeyRound, Mail } from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [step, setStep] = useState<"request" | "reset" | "done">("request");
  const [message, setMessage] = useState("");
  const [devToken, setDevToken] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleRequest(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await apiFetch<{ message: string; reset_token_preview?: string }>(
        "/api/auth/forgot-password",
        { method: "POST", body: JSON.stringify({ email }) }
      );
      setMessage(res.message);
      if (res.reset_token_preview) {
        setDevToken(res.reset_token_preview);
        setToken(res.reset_token_preview);
      }
      setStep("reset");
    } catch (err: any) {
      setError(err.message || "Could not request password reset.");
    } finally {
      setLoading(false);
    }
  }

  async function handleReset(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await apiFetch<{ message: string }>("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, new_password: newPassword }),
      });
      setMessage(res.message);
      setStep("done");
    } catch (err: any) {
      setError(err.message || "Could not reset password.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-charcoal-950 flex items-center justify-center p-4">
      <div className="w-full max-w-md cc-card p-8">
        <Link href="/" className="flex items-center gap-2.5 mb-6">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-accent-pink via-accent-yellow to-accent-cyan text-slate-950 font-bold">
            <Compass className="h-5 w-5" />
          </div>
          <span className="font-bold text-white text-lg">Reset Password</span>
        </Link>

        {error && (
          <div className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
            {error}
          </div>
        )}
        {message && (
          <div className="mb-4 rounded-xl border border-accent-cyan/40 bg-accent-cyan/10 px-4 py-3 text-sm text-cyan-100">
            {message}
          </div>
        )}

        {step === "request" && (
          <form onSubmit={handleRequest} className="space-y-4">
            <p className="text-sm text-slate-400">
              Enter your registered email to generate a secure password reset token.
            </p>
            <div className="relative">
              <Mail className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@college.edu"
                className="cc-input pl-10"
              />
            </div>
            <button type="submit" disabled={loading} className="cc-btn-primary w-full">
              {loading ? "Generating..." : "Send Reset Token"}
            </button>
          </form>
        )}

        {step === "reset" && (
          <form onSubmit={handleReset} className="space-y-4">
            {devToken && (
              <div className="rounded-xl bg-charcoal-900 border border-accent-yellow/40 p-3 text-xs text-accent-yellow">
                Dev Mode Token Preview: <code className="break-all">{devToken}</code>
              </div>
            )}
            <div>
              <label className="block text-xs text-slate-300 mb-1">Reset Token</label>
              <input
                type="text"
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
                className="cc-input"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-300 mb-1">New Strong Password</label>
              <div className="relative">
                <KeyRound className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type="password"
                  required
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="Min 8 chars, upper, lower, digit, symbol"
                  className="cc-input pl-10"
                />
              </div>
            </div>
            <button type="submit" disabled={loading} className="cc-btn-primary w-full">
              {loading ? "Updating..." : "Reset Password"}
            </button>
          </form>
        )}

        {step === "done" && (
          <Link href="/login" className="cc-btn-primary w-full text-center">
            Return to Login
          </Link>
        )}

        <p className="mt-6 text-center text-sm text-slate-400">
          <Link href="/login" className="text-accent-cyan hover:underline">
            Back to login
          </Link>
        </p>
      </div>
    </div>
  );
}
