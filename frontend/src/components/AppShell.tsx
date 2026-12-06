"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bell,
  Briefcase,
  ClipboardCheck,
  Compass,
  FileSearch,
  FileText,
  Github,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  MessageSquare,
  Mic,
  Settings,
  Sparkles,
  Target,
  X,
} from "lucide-react";
import { useAuth } from "@/components/AuthProvider";
import { apiFetch } from "@/lib/api";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/career-discovery", label: "Career Discovery", icon: Sparkles },
  { href: "/resume-analyzer", label: "Resume Analyzer", icon: FileSearch },
  { href: "/career-gap", label: "Career Gap Detector", icon: Target },
  { href: "/roadmap", label: "Career Roadmap", icon: Map },
  { href: "/jobs", label: "Job Discovery", icon: Briefcase },
  { href: "/chatbot", label: "AI Career Chatbot", icon: MessageSquare },
  { href: "/mock-interview", label: "Mock Interview", icon: Mic },
  { href: "/cover-letter", label: "Cover Letters", icon: FileText },
  { href: "/github-analyzer", label: "GitHub Analyzer", icon: Github },
  { href: "/applications", label: "Application Tracker", icon: ClipboardCheck },
  { href: "/settings", label: "Profile & Settings", icon: Settings },
];

export default function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const { user, loading, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (!loading && !user) {
      router.replace(`/login?next=${encodeURIComponent(pathname || "/dashboard")}`);
    }
  }, [loading, user, router, pathname]);

  useEffect(() => {
    if (!user) return;
    apiFetch<{ notifications: any[]; unread_count: number }>("/api/notifications")
      .then((res) => {
        setNotifications(res.notifications);
        setUnreadCount(res.unread_count);
      })
      .catch(() => {});
  }, [user, pathname]);

  async function handleMarkAllRead() {
    try {
      await apiFetch("/api/notifications/mark-all-read", { method: "POST" });
      setUnreadCount(0);
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    } catch {
      // ignore
    }
  }

  async function handleLogout() {
    await logout();
    router.push("/login");
  }

  if (loading || !user) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-charcoal-950 text-slate-300">
        <div className="flex flex-col items-center gap-3">
          <div className="h-9 w-9 animate-spin rounded-full border-2 border-accent-cyan border-t-transparent" />
          <p className="text-sm">Loading CareerCompass AI...</p>
        </div>
      </div>
    );
  }

  const SidebarContent = (
    <div className="flex h-full flex-col justify-between bg-charcoal-900 border-r border-charcoal-700/80 px-3 py-5">
      <div>
        <Link href="/dashboard" className="flex items-center gap-2.5 px-3 mb-6">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-accent-pink via-accent-yellow to-accent-cyan text-slate-950 font-bold shadow">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <div className="font-bold text-slate-100 text-sm tracking-tight">CareerCompass AI</div>
            <div className="text-[11px] text-accent-cyan">Navigate Your Future</div>
          </div>
        </Link>

        <nav aria-label="Primary Navigation" className="space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  active
                    ? "bg-gradient-to-r from-accent-pink/20 via-accent-cyan/15 to-transparent text-white border border-accent-cyan/40"
                    : "text-slate-300 hover:bg-charcoal-800 hover:text-white"
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? "text-accent-cyan" : "text-slate-400"}`} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="border-t border-charcoal-700/70 pt-4 mt-4 px-2">
        <div className="mb-3 rounded-xl bg-charcoal-800/80 p-3 border border-charcoal-700">
          <p className="text-xs font-semibold text-slate-100 truncate">{user.full_name}</p>
          <p className="text-[11px] text-slate-400 truncate">{user.email}</p>
        </div>
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-sm text-rose-300 hover:bg-rose-500/10 transition"
        >
          <LogOut className="h-4 w-4" />
          <span>Sign Out</span>
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-charcoal-950 text-slate-100 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 sticky top-0 h-screen">
        {SidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-72 h-full">{SidebarContent}</div>
          <button
            aria-label="Close navigation menu"
            onClick={() => setMobileOpen(false)}
            className="flex-1 bg-black/60"
          />
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 border-b border-charcoal-700/70 bg-charcoal-950/85 backdrop-blur-md px-4 sm:px-8 py-4 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              aria-label="Open navigation menu"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded-xl border border-charcoal-600 p-2 text-slate-300 hover:text-white"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
            <div className="min-w-0">
              <h1 className="text-lg sm:text-xl font-bold text-white truncate">{title}</h1>
              {subtitle && <p className="text-xs sm:text-sm text-slate-400 truncate">{subtitle}</p>}
            </div>
          </div>

          <div className="flex items-center gap-3 relative">
            <button
              aria-label="Notifications"
              onClick={() => setNotifOpen((v) => !v)}
              className="relative rounded-xl border border-charcoal-600 bg-charcoal-800 p-2.5 text-slate-200 hover:border-accent-cyan transition"
            >
              <Bell className="h-4 w-4" />
              {unreadCount > 0 && (
                <span className="absolute -top-1 -right-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-accent-pink px-1 text-[10px] font-bold text-white">
                  {unreadCount}
                </span>
              )}
            </button>

            {notifOpen && (
              <div className="absolute right-0 top-12 w-80 max-w-[90vw] rounded-2xl border border-charcoal-600 bg-charcoal-900 p-4 shadow-2xl z-50">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-semibold text-white">Notifications</span>
                  <button
                    onClick={handleMarkAllRead}
                    className="text-xs text-accent-cyan hover:underline"
                  >
                    Mark all read
                  </button>
                </div>
                <div className="space-y-2 max-h-72 overflow-y-auto">
                  {notifications.length === 0 ? (
                    <p className="text-xs text-slate-400">No notifications yet.</p>
                  ) : (
                    notifications.map((n) => (
                      <Link
                        key={n.id}
                        href={n.link_url || "/dashboard"}
                        onClick={() => setNotifOpen(false)}
                        className={`block rounded-xl p-2.5 border text-xs transition ${
                          n.is_read
                            ? "border-charcoal-700 bg-charcoal-800/50 text-slate-300"
                            : "border-accent-cyan/40 bg-accent-cyan/10 text-white"
                        }`}
                      >
                        <div className="font-semibold">{n.title}</div>
                        <div className="text-slate-400 mt-0.5">{n.message}</div>
                      </Link>
                    ))
                  )}
                </div>
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
