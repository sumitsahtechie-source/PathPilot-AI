import React, { useState } from "react";
import { NavLink, Link, useNavigate } from "react-router-dom";
import {
  Compass,
  ClipboardList,
  BarChart3,
  Map,
  CalendarCheck,
  LayoutDashboard,
  BookOpen,
  FileText,
  CheckSquare,
  GitCompare,
  Menu,
  X,
  Sparkles,
  UserCheck,
} from "lucide-react";
import { useStudent } from "../context/StudentContext";
import Toast from "./Toast";

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: Compass, exact: true },
  { to: "/assessment", label: "Student Assessment", icon: ClipboardList },
  { to: "/skill-gap", label: "Skill Gap Analyzer", icon: BarChart3 },
  { to: "/roadmap", label: "Career Roadmap", icon: Map },
  { to: "/planner", label: "Weekly Planner", icon: CalendarCheck },
  { to: "/dashboard", label: "Progress Dashboard", icon: LayoutDashboard },
  { to: "/resources", label: "Resource Library", icon: BookOpen },
  { to: "/resume", label: "Resume Analyzer", icon: FileText },
  { to: "/internship-readiness", label: "Internship Readiness", icon: CheckSquare },
  { to: "/compare", label: "Career Compare", icon: GitCompare },
];

export default function Layout({ children }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [loadingDemo, setLoadingDemo] = useState(false);
  const { activeStudent, loadSampleDemoStudent, toast, clearToast } = useStudent();
  const navigate = useNavigate();

  const handleLoadDemo = async () => {
    setLoadingDemo(true);
    try {
      await loadSampleDemoStudent();
      navigate("/dashboard");
    } finally {
      setLoadingDemo(false);
    }
  };

  const navLinkClass = ({ isActive }) =>
    `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
      isActive
        ? "bg-indigo-50 text-indigo-700"
        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
    }`;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Mobile Header */}
      <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3 lg:hidden">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-sm">
            <Compass className="h-5 w-5" />
          </div>
          <div>
            <span className="text-base font-bold tracking-tight text-slate-900">PathPilot AI</span>
            <span className="block text-[11px] font-medium text-slate-500">Cosmo Hacks 2026</span>
          </div>
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          aria-label="Toggle navigation menu"
          className="rounded-lg border border-slate-200 p-2 text-slate-700 hover:bg-slate-100"
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </header>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-50 flex w-72 flex-col bg-white p-4 shadow-xl">
            <div className="mb-4 flex items-center justify-between border-b border-slate-100 pb-3">
              <span className="text-base font-bold text-slate-900">Navigation</span>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                className="rounded-lg p-1 text-slate-500 hover:bg-slate-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <nav className="flex-1 space-y-1 overflow-y-auto">
              {NAV_ITEMS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.exact}
                  className={navLinkClass}
                  onClick={() => setMobileOpen(false)}
                >
                  <item.icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </nav>
            <div className="mt-4 space-y-2 border-t border-slate-100 pt-3">
              {activeStudent && (
                <div className="rounded-xl bg-slate-50 p-2.5 text-xs">
                  <p className="font-semibold text-slate-900">{activeStudent.name}</p>
                  <p className="text-indigo-700">{activeStudent.target_career_title}</p>
                </div>
              )}
              <button
                type="button"
                onClick={async () => {
                  setMobileOpen(false);
                  await handleLoadDemo();
                }}
                disabled={loadingDemo}
                className="flex w-full items-center justify-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <Sparkles className="h-3.5 w-3.5 text-indigo-600" />
                {loadingDemo ? "Loading Demo..." : "Load Sample Demo"}
              </button>
              <Link
                to="/assessment"
                onClick={() => setMobileOpen(false)}
                className="flex w-full items-center justify-center rounded-xl bg-indigo-600 px-3 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                New Student Profile
              </Link>
            </div>
          </aside>
        </div>
      )}

      <div className="flex">
        {/* Desktop Sidebar */}
        <aside className="hidden lg:fixed lg:inset-y-0 lg:flex lg:w-64 lg:flex-col lg:border-r lg:border-slate-200 lg:bg-white">
          <div className="flex h-16 items-center gap-3 border-b border-slate-100 px-5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-sm">
              <Compass className="h-5 w-5" />
            </div>
            <div>
              <Link to="/" className="text-base font-bold tracking-tight text-slate-900">
                PathPilot AI
              </Link>
              <p className="text-[11px] font-medium text-slate-500">Career Navigation Engine</p>
            </div>
          </div>

          <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
            {NAV_ITEMS.map((item) => (
              <NavLink key={item.to} to={item.to} end={item.exact} className={navLinkClass}>
                <item.icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            ))}
          </nav>

          <div className="border-t border-slate-100 p-4">
            <div className="rounded-xl bg-slate-50 p-3 text-xs text-slate-600">
              <p className="font-semibold text-slate-800">Local AI Engine Active</p>
              <p className="mt-1 leading-relaxed">
                Runs 100% locally with explainable weighted scoring, topological sorting &amp; Scikit-learn TF-IDF.
              </p>
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <div className="flex min-h-screen min-w-0 flex-1 flex-col lg:pl-64">
          {/* Desktop Context Topbar */}
          <div className="sticky top-0 z-20 hidden items-center justify-between border-b border-slate-200 bg-white/95 px-8 py-3 backdrop-blur lg:flex">
            <div className="flex items-center gap-3">
              {activeStudent ? (
                <div className="flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs">
                  <UserCheck className="h-3.5 w-3.5 text-indigo-600" />
                  <span className="font-semibold text-slate-800">{activeStudent.name}</span>
                  <span className="text-slate-400">•</span>
                  <span className="font-medium text-indigo-700">
                    {activeStudent.target_career_title}
                  </span>
                  {activeStudent.is_sample && (
                    <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
                      Sample Data
                    </span>
                  )}
                </div>
              ) : (
                <span className="text-xs font-medium text-slate-500">
                  No active student profile selected
                </span>
              )}
            </div>

            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleLoadDemo}
                disabled={loadingDemo}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50"
              >
                <Sparkles className="h-3.5 w-3.5 text-indigo-600" />
                {loadingDemo ? "Loading Demo..." : "Load Sample Demo"}
              </button>
              <Link
                to="/assessment"
                className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700"
              >
                New Student Profile
              </Link>
            </div>
          </div>

          <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
            {children}
          </main>
        </div>
      </div>

      <Toast toast={toast} onClose={clearToast} />
    </div>
  );
}
