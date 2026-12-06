import React, { useEffect, useState } from "react";
import { GitCompare, Info, Clock, CheckCircle2 } from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import LoadingSpinner from "../components/LoadingSpinner";
import SkillBadge from "../components/SkillBadge";

export default function CareerComparePage() {
  const { careers, activeStudent, showToast } = useStudent();
  const [careerA, setCareerA] = useState("ai-ml-engineer");
  const [careerB, setCareerB] = useState("backend-developer");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (careers.length < 2 || careerA === careerB) return;
    let active = true;
    async function runCompare() {
      setLoading(true);
      try {
        const res = await api.compareCareers({
          career_a_slug: careerA,
          career_b_slug: careerB,
          student_id: activeStudent?.id || null,
          daily_hours: activeStudent?.daily_hours || 2.0,
        });
        if (active) setComparison(res);
      } catch (err) {
        if (active) showToast(err.message || "Comparison failed.", "error");
      } finally {
        if (active) setLoading(false);
      }
    }
    runCompare();
    return () => {
      active = false;
    };
  }, [careerA, careerB, careers.length, activeStudent?.id, activeStudent?.daily_hours, showToast]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
          <GitCompare className="h-6 w-6 text-indigo-600" />
          Career Path Comparison
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Compare two target roles based on your current skills, overlapping requirements,
          projects, and estimated learning effort.
        </p>
      </div>

      {/* Career Pickers */}
      <div className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:grid-cols-2">
        <div>
          <label htmlFor="compare-a" className="block text-xs font-semibold text-slate-600">
            Career Path A
          </label>
          <select
            id="compare-a"
            value={careerA}
            onChange={(e) => setCareerA(e.target.value)}
            className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-semibold"
          >
            {careers.map((c) => (
              <option key={c.slug} value={c.slug} disabled={c.slug === careerB}>
                {c.title}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="compare-b" className="block text-xs font-semibold text-slate-600">
            Career Path B
          </label>
          <select
            id="compare-b"
            value={careerB}
            onChange={(e) => setCareerB(e.target.value)}
            className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-semibold"
          >
            {careers.map((c) => (
              <option key={c.slug} value={c.slug} disabled={c.slug === careerA}>
                {c.title}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading || !comparison ? (
        <LoadingSpinner label="Comparing career skill graphs and effort estimates..." />
      ) : (
        <div className="space-y-6">
          {/* Recommendation Banner */}
          <div className="rounded-2xl border border-indigo-200 bg-indigo-50/60 p-5">
            <p className="text-sm font-semibold text-slate-900">{comparison.recommendation_note}</p>
            <p className="mt-2 flex items-start gap-1.5 text-xs text-slate-600">
              <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600" />
              <span>{comparison.career_a.effort_disclaimer}</span>
            </p>
          </div>

          {/* Two Column Comparison */}
          <div className="grid gap-5 lg:grid-cols-2">
            {[comparison.career_a, comparison.career_b].map((col) => (
              <div key={col.career_slug} className="rounded-2xl border border-slate-200 bg-white p-6">
                <h2 className="text-xl font-bold text-slate-900">{col.career_title}</h2>
                <p className="mt-1 text-xs text-slate-600">{col.tagline}</p>

                <div className="mt-4 grid grid-cols-2 gap-3">
                  <div className="rounded-xl bg-indigo-50 p-3.5">
                    <p className="text-xs font-semibold text-indigo-700">Your Readiness</p>
                    <p className="mt-1 text-2xl font-extrabold tabular-nums text-indigo-900">
                      {col.current_readiness_score}%
                    </p>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3.5">
                    <p className="text-xs font-semibold text-slate-600">
                      Estimated Effort (Not Guaranteed)
                    </p>
                    <p className="mt-1 flex items-center gap-1.5 text-xl font-extrabold tabular-nums text-slate-900">
                      <Clock className="h-4 w-4 text-slate-500" />~{col.estimated_learning_hours}h
                      <span className="text-xs font-medium text-slate-500">
                        (~{col.estimated_weeks_at_daily_hours} wks)
                      </span>
                    </p>
                  </div>
                </div>

                <div className="mt-4 flex items-center justify-between border-y border-slate-100 py-3 text-xs">
                  <span>
                    Required Skills: <strong>{col.required_skill_count}</strong>
                  </span>
                  <span className="text-emerald-700">
                    Strong: <strong>{col.strong_skills_count}</strong>
                  </span>
                  <span className="text-rose-700">
                    Skill Gaps: <strong>{col.gap_skills_count}</strong>
                  </span>
                </div>

                <div className="mt-4">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Top Priority Gaps
                  </h3>
                  {col.top_missing_skills.length === 0 ? (
                    <p className="mt-2 flex items-center gap-1.5 text-xs font-semibold text-emerald-700">
                      <CheckCircle2 className="h-4 w-4" /> No gaps remaining!
                    </p>
                  ) : (
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {col.top_missing_skills.map((sk) => (
                        <span
                          key={sk}
                          className="rounded-lg border border-rose-200 bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-800"
                        >
                          {sk}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="mt-5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    Recommended Projects
                  </h3>
                  <div className="mt-2 space-y-2">
                    {col.suggested_projects.map((proj) => (
                      <div key={proj.title} className="rounded-xl bg-slate-50 p-3 text-xs">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-slate-900">{proj.title}</span>
                          <SkillBadge label={proj.difficulty} />
                        </div>
                        <p className="mt-1 text-slate-600">{proj.description}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Skill Overlap Matrix */}
          <div className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-6 md:grid-cols-3">
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-700">
                Shared Core Skills ({comparison.shared_skills.length})
              </h3>
              <ul className="mt-2 space-y-1 text-xs text-slate-700">
                {comparison.shared_skills.map((s) => (
                  <li key={s}>• {s}</li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                Unique to {comparison.career_a.career_title} ({comparison.unique_to_a.length})
              </h3>
              <ul className="mt-2 space-y-1 text-xs text-slate-700">
                {comparison.unique_to_a.map((s) => (
                  <li key={s}>• {s}</li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-amber-700">
                Unique to {comparison.career_b.career_title} ({comparison.unique_to_b.length})
              </h3>
              <ul className="mt-2 space-y-1 text-xs text-slate-700">
                {comparison.unique_to_b.map((s) => (
                  <li key={s}>• {s}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
