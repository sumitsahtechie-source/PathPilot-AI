import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  LayoutDashboard,
  CheckCircle2,
  Clock,
  Award,
  TrendingUp,
  ArrowRight,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";

const PIE_COLORS = ["#059669", "#d97706", "#e11d48"];

export default function DashboardPage() {
  const { activeStudent, showToast } = useStudent();
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!activeStudent?.id) return;
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const data = await api.getDashboard(activeStudent.id);
        if (active) setDashboard(data);
      } catch (err) {
        if (active) showToast(err.message || "Failed to load dashboard.", "error");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [activeStudent?.id, showToast]);

  if (!activeStudent) {
    return (
      <EmptyState
        icon={LayoutDashboard}
        title="No Student Dashboard Available"
        description="Complete your student assessment or load the sample student to inspect live progress metrics."
        actionLabel="Start Assessment"
        actionTo="/assessment"
      />
    );
  }

  if (loading || !dashboard) {
    return <LoadingSpinner label="Calculating live dashboard metrics from database..." />;
  }

  const pieData = [
    { name: "Strong", value: dashboard.skill_status_counts.Strong || 0 },
    { name: "Weak", value: dashboard.skill_status_counts.Weak || 0 },
    { name: "Missing", value: dashboard.skill_status_counts.Missing || 0 },
  ].filter((d) => d.value > 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <LayoutDashboard className="h-6 w-6 text-indigo-600" />
            Student Progress Dashboard
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Live persisted metrics for{" "}
            <strong className="text-slate-900">{dashboard.student_name}</strong> targeting{" "}
            <strong className="text-indigo-700">{dashboard.target_career_title}</strong>
          </p>
        </div>

        <Link
          to="/planner"
          className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
        >
          Update Weekly Tasks
          <ArrowRight className="h-4 w-4" />
        </Link>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Career Readiness</span>
            <Award className="h-4 w-4 text-indigo-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-indigo-600">
            {dashboard.career_readiness_score}%
          </p>
          <p className="mt-1 text-xs text-slate-600">{dashboard.readiness_band}</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Roadmap Progress</span>
            <TrendingUp className="h-4 w-4 text-emerald-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900">
            {dashboard.overall_progress_pct}%
          </p>
          <p className="mt-1 text-xs text-slate-600 tabular-nums">
            {dashboard.roadmap_tasks_completed} of {dashboard.roadmap_tasks_total} tasks completed
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Skills Mastered</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900">
            {dashboard.skills_completed}{" "}
            <span className="text-lg font-semibold text-slate-400">
              / {dashboard.total_career_skills}
            </span>
          </p>
          <p className="mt-1 text-xs text-slate-600 tabular-nums">
            {dashboard.skills_remaining} skills remaining to target level
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Study Hours Logged</span>
            <Clock className="h-4 w-4 text-amber-600" />
          </div>
          <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900">
            {dashboard.hours_completed}h
          </p>
          <p className="mt-1 text-xs text-slate-600 tabular-nums">
            {dashboard.hours_remaining}h remaining • Weekly rate: {dashboard.weekly_completion_rate}%
          </p>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid gap-5 lg:grid-cols-12">
        <div className="min-w-0 rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-7">
          <h2 className="text-sm font-bold text-slate-900">Weekly Task Progress</h2>
          <p className="text-xs text-slate-500">
            Planned vs. completed tasks per week stored in SQLite.
          </p>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dashboard.weekly_progress_series} margin={{ top: 8, right: 12, left: -16, bottom: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="week" tick={{ fontSize: 11, fill: "#475569" }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="completed_tasks" name="Completed Tasks" fill="#059669" radius={[4, 4, 0, 0]} />
                <Bar dataKey="planned_tasks" name="Planned Tasks" fill="#cbd5e1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="min-w-0 rounded-2xl border border-slate-200 bg-white p-6 lg:col-span-5">
          <h2 className="text-sm font-bold text-slate-900">Career Skill Distribution</h2>
          <p className="text-xs text-slate-500">
            Current skill readiness status across all required competencies.
          </p>
          <div className="mt-4 h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={88}
                  paddingAngle={4}
                >
                  {pieData.map((entry, idx) => (
                    <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Phase Completion & Recent Activity */}
      <div className="grid gap-5 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="text-sm font-bold text-slate-900">Phase Completion Breakdown</h2>
          <div className="mt-4 space-y-4">
            {dashboard.phase_breakdown.map((phase) => {
              const pct = phase.total > 0 ? Math.round((phase.completed / phase.total) * 100) : 0;
              return (
                <div key={phase.phase}>
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-slate-800">{phase.phase} Phase</span>
                    <span className="tabular-nums text-slate-600">
                      {phase.completed}/{phase.total} tasks ({pct}%)
                    </span>
                  </div>
                  <div className="mt-1.5 h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="text-sm font-bold text-slate-900">Recently Completed Tasks</h2>
          {dashboard.recent_completed_tasks.length === 0 ? (
            <p className="mt-4 text-sm text-slate-500">
              No tasks completed yet. Head to the{" "}
              <Link to="/planner" className="font-semibold text-indigo-600 underline">
                Weekly Planner
              </Link>{" "}
              to check off your first milestone!
            </p>
          ) : (
            <ul className="mt-4 space-y-2.5">
              {dashboard.recent_completed_tasks.map((item) => (
                <li
                  key={item.task_id}
                  className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5 text-xs"
                >
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
                    <span className="font-semibold text-slate-800">{item.title}</span>
                  </div>
                  <span className="shrink-0 text-slate-500 tabular-nums">
                    Week {item.week_number} • {item.estimated_hours}h
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
