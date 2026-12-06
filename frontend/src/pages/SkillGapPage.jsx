import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BarChart3,
  Calculator,
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Sparkles,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import SkillBadge from "../components/SkillBadge";

export default function SkillGapPage() {
  const { activeStudent, careers, showToast } = useStudent();
  const [selectedCareerSlug, setSelectedCareerSlug] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState("all");

  useEffect(() => {
    if (activeStudent?.target_career_slug) {
      setSelectedCareerSlug(activeStudent.target_career_slug);
    }
  }, [activeStudent?.id, activeStudent?.target_career_slug]);

  useEffect(() => {
    if (!activeStudent || !selectedCareerSlug) return;
    let active = true;
    async function runAnalysis() {
      setLoading(true);
      try {
        const res = await api.analyzeSkills({
          student_id: activeStudent.id,
          target_career_slug: selectedCareerSlug,
        });
        if (active) setAnalysis(res);
      } catch (err) {
        if (active) showToast(err.message || "Skill analysis failed.", "error");
      } finally {
        if (active) setLoading(false);
      }
    }
    runAnalysis();
    return () => {
      active = false;
    };
  }, [activeStudent, selectedCareerSlug, showToast]);

  if (!activeStudent) {
    return (
      <EmptyState
        icon={BarChart3}
        title="No Active Student Profile"
        description="Complete a quick Student Assessment or load the Sample Demo student to run the weighted skill-gap analyzer."
        actionLabel="Start Assessment"
        actionTo="/assessment"
      />
    );
  }

  if (loading || !analysis) {
    return <LoadingSpinner label="Running explainable weighted skill-gap analysis..." />;
  }

  const chartData = analysis.all_skills_breakdown.map((s) => ({
    name: s.skill_name.length > 14 ? `${s.skill_name.slice(0, 13)}…` : s.skill_name,
    Current: s.current_level,
    Target: s.target_level,
  }));

  const tabItems =
    tab === "strong"
      ? analysis.strong_skills
      : tab === "weak"
      ? analysis.weak_skills
      : tab === "missing"
      ? analysis.missing_skills
      : analysis.all_skills_breakdown;

  return (
    <div className="space-y-6">
      {/* Header + Career switcher */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <BarChart3 className="h-6 w-6 text-indigo-600" />
            AI Skill Gap Analyzer
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Transparent weighted evaluation for{" "}
            <strong className="text-slate-900">{activeStudent.name}</strong>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <label htmlFor="gap-career-select" className="text-xs font-semibold text-slate-600">
            Target Role:
          </label>
          <select
            id="gap-career-select"
            value={selectedCareerSlug}
            onChange={(e) => setSelectedCareerSlug(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            {careers.map((c) => (
              <option key={c.slug} value={c.slug}>
                {c.title}
              </option>
            ))}
          </select>
          <Link
            to="/roadmap"
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
          >
            View Roadmap
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>

      {/* Top Readiness & Formula Breakdown */}
      <div className="grid gap-5 lg:grid-cols-12">
        <div className="min-w-0 rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-5">
          <p className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Weighted Career Readiness Score
          </p>
          <div className="mt-3 flex items-baseline gap-3">
            <span className="text-4xl font-extrabold tabular-nums text-indigo-600">
              {analysis.readiness_score}%
            </span>
            <span className="text-sm font-semibold text-slate-700">{analysis.readiness_band}</span>
          </div>

          <div className="mt-4 h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full bg-indigo-600 transition-all"
              style={{ width: `${Math.min(100, analysis.readiness_score)}%` }}
            />
          </div>

          <div className="mt-5 grid grid-cols-3 gap-3 text-center">
            <div className="rounded-xl bg-emerald-50 p-3">
              <p className="text-xl font-bold tabular-nums text-emerald-700">
                {analysis.calculation_breakdown.strong_count}
              </p>
              <p className="text-xs font-semibold text-emerald-800">Strong</p>
            </div>
            <div className="rounded-xl bg-amber-50 p-3">
              <p className="text-xl font-bold tabular-nums text-amber-700">
                {analysis.calculation_breakdown.weak_count}
              </p>
              <p className="text-xs font-semibold text-amber-800">Weak</p>
            </div>
            <div className="rounded-xl bg-rose-50 p-3">
              <p className="text-xl font-bold tabular-nums text-rose-700">
                {analysis.calculation_breakdown.missing_count}
              </p>
              <p className="text-xs font-semibold text-rose-800">Missing</p>
            </div>
          </div>

          <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-700">
            <div className="flex items-center gap-1.5 font-bold text-slate-900">
              <Calculator className="h-3.5 w-3.5 text-indigo-600" />
              How This Score Is Calculated
            </div>
            <p className="mt-1.5 font-mono text-[11px] text-slate-600">
              {analysis.calculation_breakdown.formula}
            </p>
            <p className="mt-2">
              Earned Weight:{" "}
              <strong className="tabular-nums text-slate-900">
                {analysis.calculation_breakdown.earned_weight}
              </strong>{" "}
              /{" "}
              <strong className="tabular-nums text-slate-900">
                {analysis.calculation_breakdown.total_weight}
              </strong>{" "}
              = <strong className="text-indigo-700">{analysis.readiness_score}%</strong>
            </p>
          </div>
        </div>

        {/* Chart: Current vs Target Levels */}
        <div className="min-w-0 rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-7">
          <h2 className="text-sm font-bold text-slate-900">
            Current vs. Target Proficiency (1 = Beginner, 4 = Expert)
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Directly compares your assessed level against {analysis.career_title} requirements.
          </p>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 12, left: -16, bottom: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis
                  dataKey="name"
                  tick={{ fontSize: 11, fill: "#475569" }}
                  angle={-25}
                  textAnchor="end"
                  interval={0}
                />
                <YAxis domain={[0, 4]} ticks={[0, 1, 2, 3, 4]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend verticalAlign="top" height={32} />
                <Bar dataKey="Current" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Target" fill="#cbd5e1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recommended Next Skills */}
      {analysis.recommended_next_skills.length > 0 && (
        <div className="rounded-2xl border border-indigo-200 bg-indigo-50/50 p-6">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-indigo-600" />
            <h2 className="text-base font-bold text-slate-900">
              Recommended Next Skills (Prerequisite-Aware Priority Order)
            </h2>
          </div>
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {analysis.recommended_next_skills.map((item, idx) => (
              <div key={item.skill_slug} className="min-w-0 rounded-xl border border-indigo-100 bg-white p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex min-w-0 items-center gap-2">
                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white">
                      {idx + 1}
                    </span>
                    <span className="font-bold text-slate-900">{item.skill_name}</span>
                  </div>
                  <div className="flex shrink-0 items-center gap-1.5">
                    {item.readiness_gain_pct > 0 && (
                      <span className="whitespace-nowrap rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-bold tabular-nums text-emerald-700">
                        +{item.readiness_gain_pct}% gain
                      </span>
                    )}
                    <SkillBadge label={item.priority_label} />
                  </div>
                </div>
                <p className="mt-2 text-xs leading-relaxed text-slate-600">{item.why_recommended}</p>
                <p className="mt-2 rounded-lg bg-slate-50 px-3 py-2 text-xs font-medium text-slate-800">
                  Next step: {item.next_action}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Detailed Skill Breakdown Table / Cards */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-base font-bold text-slate-900">
            Complete Skill Breakdown ({analysis.career_title})
          </h2>
          <div className="flex flex-wrap gap-2">
            {[
              { key: "all", label: `All (${analysis.all_skills_breakdown.length})` },
              { key: "strong", label: `Strong (${analysis.strong_skills.length})` },
              { key: "weak", label: `Weak (${analysis.weak_skills.length})` },
              { key: "missing", label: `Missing (${analysis.missing_skills.length})` },
            ].map((t) => (
              <button
                key={t.key}
                type="button"
                onClick={() => setTab(t.key)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  tab === t.key
                    ? "bg-indigo-600 text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-4 space-y-3">
          {tabItems.map((item) => (
            <div
              key={item.skill_slug}
              className="rounded-xl border border-slate-200 p-4 transition hover:border-slate-300"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  {item.status === "Strong" ? (
                    <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                  ) : item.status === "Weak" ? (
                    <AlertTriangle className="h-5 w-5 text-amber-600" />
                  ) : (
                    <XCircle className="h-5 w-5 text-rose-600" />
                  )}
                  <div>
                    <span className="font-bold text-slate-900">{item.skill_name}</span>
                    <span className="ml-2 text-xs text-slate-500">
                      {item.phase} • Weight {item.weight}/10 ({item.importance})
                    </span>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-medium text-slate-600">
                    Current: <strong>{item.current_level_label}</strong> → Target:{" "}
                    <strong>{item.target_level_label}</strong>
                  </span>
                  <SkillBadge label={item.status} />
                  <div className="flex shrink-0 items-center gap-1.5">
                    {item.readiness_gain_pct > 0 && (
                      <span className="whitespace-nowrap rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-bold tabular-nums text-emerald-700">
                        +{item.readiness_gain_pct}% gain
                      </span>
                    )}
                    <SkillBadge label={item.priority_label} />
                  </div>
                </div>
              </div>

              <p className="mt-2.5 text-xs leading-relaxed text-slate-600">
                <strong className="text-slate-800">Why it matters:</strong> {item.why_recommended}
              </p>
              <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
                <span>
                  Score contribution:{" "}
                  <strong className="tabular-nums text-slate-800">
                    {item.weighted_earned} / {item.weighted_max}
                  </strong>
                </span>
                {item.estimated_remaining_hours > 0 && (
                  <span>
                    Estimated effort:{" "}
                    <strong className="tabular-nums text-slate-800">
                      ~{item.estimated_remaining_hours} hrs
                    </strong>
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Career Profile Similarity (Scikit-learn TF-IDF) */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h2 className="text-base font-bold text-slate-900">
          Skill-Profile Alignment Across All 7 Careers
        </h2>
        <p className="mt-1 text-xs text-slate-600">
          {analysis.calculation_breakdown.similarity_note}
        </p>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {analysis.career_profile_similarities.map((sim) => (
            <div key={sim.career_slug} className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-slate-800">{sim.career_title}</span>
                <span className="text-sm font-extrabold tabular-nums text-indigo-600">
                  {sim.similarity_score}%
                </span>
              </div>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className="h-full rounded-full bg-indigo-500"
                  style={{ width: `${Math.min(100, sim.similarity_score)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
