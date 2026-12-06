import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/AuthProvider";

export const metadata: Metadata = {
  title: "CareerCompass AI — Navigate Your Future. Discover Your Potential.",
  description:
    "Complete AI-Powered Career Development Platform powered by OpenRouter & NVIDIA Nemotron. Built for PromptWars × Narayana 2026.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-charcoal-950 text-slate-100">
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
