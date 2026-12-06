import React from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  CalendarCheck,
  CheckCircle2,
  Compass,
  FileText,
  GitCompare,
  Layers,
  Map,
  Sparkles,
  Target,
} from "lucide-react";
import { useStudent } from "../context/StudentContext";

const HIGHLIGHTS = [
  {
    icon: BarChart3,
    title: "Explainable Skill Gap Analyzer",
    desc: "Weighted readiness scoring shows strong, weak, and missing skills—with transparent math and zero black-box guesses.",
  },
  {
    icon: Map,
    title: "Dependency-Aware Roadmap",
    desc: "Topological prerequisite sequencing ensures you learn Python & Statistics before Machine Learning and Deep Learning.",
  },
  {
    icon: CalendarCheck,
    title: "Adaptive Weekly & Daily Planner",
    desc: "Schedules tasks around your daily study hours and timeline, persisting completion directly in SQLite.",
  },
  {
    icon: FileText,
    title: "In-Memory PDF Resume Analyzer",
    desc: "Extracts your skills locally using pdfplumber + TF-IDF and highlights missing role keywords without storing your PDF.",
  },
  {
    icon: CheckCircle2,
    title: "Internship Readiness Checklist",
    desc: "Practical tracker across DSA, Coding, Projects, GitHub, Resume, Communication, and Mock Interviews.",
  },
  {
    icon: GitCompare,
    title: "Career Path Comparison",
    desc: "Compare two target roles side-by-side on overlapping skills, readiness score, and estimated learning effort.",
  },
];

const STEPS = [
  {
    step: "01",
    title: "Complete Student Assessment",
    desc: "Enter your degree, academic year, daily study hours, learning style, and current skill proficiencies.",
  },
  {
    step: "02",
    title: "Run Explainable Gap Analysis",
    desc: "See exactly why each skill is required for your target role, what is missing, and what to learn next.",
  },
  {
    step: "03",
    title: "Follow Your Personalized Roadmap",
    desc: "Work through Beginner, Intermediate, and Advanced weekly milestones, exercises, and portfolio projects.",
  },
  {
    step: "04",
    title: "Track Progress & Internship Readiness",
    desc: "Mark daily tasks complete, analyze your PDF resume, and watch your real readiness metrics climb.",
  },
];

export default function LandingPage() {
  const { careers, skillsCatalog, loadSampleDemoStudent } = useStudent();
  const navigate = useNavigate();

  const handleTryDemo = async () => {
    await loadSampleDemoStudent();
    navigate("/skill-gap");
  };

  return (
    <div className="space-y-12 pb-12">
      {/* Hero Section */}
      <section className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm sm:p-10">
        <div className="inline-flex items-center gap-2 rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
          <Sparkles className="h-3.5 w-3.5" />
          Cosmo Hacks 2026 • Tech for Student &amp; Community Life
        </div>

        <div className="mt-5 grid gap-8 lg:grid-cols-12 lg:items-center">
          <div className="lg:col-span-7">
            <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl lg:text-5xl">
              From Your Current Skills to Your Dream Career.
            </h1>
            <p className="mt-4 text-base leading-relaxed text-slate-600 sm:text-lg">
              PathPilot AI does not just tell college students what career to choose. It shows you
              exactly <strong className="font-semibold text-slate-800">what skills you are missing</strong>,{" "}
              <strong className="font-semibold text-slate-800">why each skill matters</strong>,{" "}
              <strong className="font-semibold text-slate-800">what to learn next</strong>, and{" "}
              <strong className="font-semibold text-slate-800">how to measure your progress</strong>.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                to="/assessment"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
              >
                Start Your Assessment
                <ArrowRight className="h-4 w-4" />
              </Link>
              <button
                type="button"
                onClick={handleTryDemo}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              >
                <Compass className="h-4 w-4 text-indigo-600" />
                Explore Sample Demo Flow
              </button>
            </div>

            <div className="mt-6 flex flex-wrap gap-6 border-t border-slate-100 pt-5 text-xs text-slate-600">
              <div>
                <span className="block text-lg font-extrabold tabular-nums text-slate-900">
                  {careers.length || 7}
                </span>
                <span>Mapped Career Tracks</span>
              </div>
              <div>
                <span className="block text-lg font-extrabold tabular-nums text-slate-900">
                  {skillsCatalog.length || 20}
                </span>
                <span>Core Technical Skill Clusters</span>
              </div>
              <div>
                <span className="block text-lg font-extrabold tabular-nums text-slate-900">
                  100% Local
                </span>
                <span>Explainable Scoring (No Paid APIs)</span>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-6 lg:col-span-5">
            <h2 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wider text-slate-500">
              <Target className="h-4 w-4 text-indigo-600" />
              The Student Problem We Solve
            </h2>
            <ul className="mt-4 space-y-3 text-sm text-slate-700">
              <li className="flex items-start gap-2.5">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-rose-500" />
                <span>Unclear which technical skills target internships actually require</span>
              </li>
              <li className="flex items-start gap-2.5">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-rose-500" />
                <span>Jumping into advanced topics without prerequisite foundations</span>
              </li>
              <li className="flex items-start gap-2.5">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-rose-500" />
                <span>No structured weekly plan adapted to college semester hours</span>
              </li>
              <li className="flex items-start gap-2.5">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-emerald-600" />
                <span className="font-medium text-slate-900">
                  PathPilot AI turns ambiguity into an adaptive, measurable weekly roadmap.
                </span>
              </li>
            </ul>
          </div>
        </div>
      </section>

      {/* Supported Careers */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-slate-900">7 Structured Career Tracks</h2>
            <p className="text-sm text-slate-600">
              Mapped with skill weights, prerequisites, difficulty levels, projects, and curated resources.
            </p>
          </div>
          <Link
            to="/compare"
            className="inline-flex items-center gap-1.5 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
          >
            Compare any two careers
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {careers.map((career) => (
            <div
              key={career.slug}
              className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-indigo-200 hover:shadow-sm"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <h3 className="font-bold text-slate-900">{career.title}</h3>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-700">
                    {career.skill_count} skills
                  </span>
                </div>
                <p className="mt-2 text-sm text-slate-600">{career.tagline}</p>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                <span className="text-slate-500">
                  Base depth: <strong className="text-slate-700">{career.total_base_hours} hrs</strong>
                </span>
                <Link
                  to={`/assessment?career=${career.slug}`}
                  className="font-semibold text-indigo-600 hover:text-indigo-700"
                >
                  Select Path →
                </Link>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Features Grid */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Built as a Complete Career Copilot</h2>
          <p className="text-sm text-slate-600">
            Zero paid API keys required — every analysis runs reliably on our local FastAPI + Scikit-learn engine.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {HIGHLIGHTS.map((item) => (
            <div key={item.title} className="rounded-2xl border border-slate-200 bg-white p-5">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                <item.icon className="h-5 w-5" />
              </div>
              <h3 className="mt-4 font-bold text-slate-900">{item.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="rounded-3xl border border-slate-200 bg-white p-6 sm:p-8">
        <div className="flex items-center gap-2">
          <Layers className="h-5 w-5 text-indigo-600" />
          <h2 className="text-xl font-bold text-slate-900">How PathPilot AI Works</h2>
        </div>
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((item) => (
            <div key={item.step} className="rounded-2xl bg-slate-50 p-4">
              <span className="text-xs font-extrabold tracking-widest text-indigo-600">
                STEP {item.step}
              </span>
              <h3 className="mt-2 font-bold text-slate-900">{item.title}</h3>
              <p className="mt-1.5 text-sm text-slate-600">{item.desc}</p>
            </div>
          ))}
        </div>
        <div className="mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-slate-100 pt-5">
          <div className="flex items-center gap-2 text-sm text-slate-600">
            <BookOpen className="h-4 w-4 text-indigo-600" />
            <span>Every recommendation links to verified documentation and free practice platforms.</span>
          </div>
          <Link
            to="/resources"
            className="text-sm font-semibold text-indigo-600 hover:text-indigo-700"
          >
            Browse Resource Library →
          </Link>
        </div>
      </section>
    </div>
  );
}
