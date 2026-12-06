import React, { useMemo, useState } from "react";
import { CalendarCheck, CheckCircle2, Circle, Clock, Filter } from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import EmptyState from "../components/EmptyState";
import SkillBadge from "../components/SkillBadge";

export default function PlannerPage() {
  const { activeStudent, activeRoadmap, loadRoadmap, showToast } = useStudent();
  const [selectedWeek, setSelectedWeek] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");
  const [updatingId, setUpdatingId] = useState(null);

  const filteredWeeks = useMemo(() => {
    if (!activeRoadmap) return [];
    return activeRoadmap.weekly_milestones
      .filter((w) => selectedWeek === "all" || String(w.week_number) === selectedWeek)
      .map((w) => ({
        ...w,
        tasks: w.tasks.filter((t) => {
          if (statusFilter === "completed") return t.completed;
          if (statusFilter === "pending") return !t.completed;
          return true;
        }),
      }))
      .filter((w) => w.tasks.length > 0);
  }, [activeRoadmap, selectedWeek, statusFilter]);

  if (!activeStudent || !activeRoadmap) {
    return (
      <EmptyState
        icon={CalendarCheck}
        title="No Active Study Plan Yet"
        description="Complete an assessment or load the sample student to organize your weekly goals and daily study tasks."
        actionLabel="Go to Assessment"
        actionTo="/assessment"
      />
    );
  }

  const toggleTask = async (task) => {
    setUpdatingId(task.id);
    try {
      await api.updateProgress({
        student_id: activeStudent.id,
        roadmap_id: activeRoadmap.id,
        task_id: task.id,
        completed: !task.completed,
      });
      await loadRoadmap(activeRoadmap.id);
      showToast(
        !task.completed ? "Task marked complete and saved!" : "Task moved back to pending.",
        "success"
      );
    } catch (err) {
      showToast(err.message || "Could not update task.", "error");
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <CalendarCheck className="h-6 w-6 text-indigo-600" />
            Weekly &amp; Daily Study Planner
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Check off daily tasks as you learn. Completion updates your live dashboard and readiness score.
          </p>
        </div>

        <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-right">
          <p className="text-xs font-semibold text-indigo-700">Roadmap Completion</p>
          <p className="text-lg font-extrabold tabular-nums text-indigo-900">
            {activeRoadmap.completed_tasks} / {activeRoadmap.total_tasks} tasks (
            {activeRoadmap.completion_percentage}%)
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 rounded-2xl border border-slate-200 bg-white p-4">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-600">
          <Filter className="h-4 w-4 text-indigo-600" />
          Filter:
        </div>

        <select
          aria-label="Filter by week"
          value={selectedWeek}
          onChange={(e) => setSelectedWeek(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700"
        >
          <option value="all">All Weeks ({activeRoadmap.weekly_milestones.length})</option>
          {activeRoadmap.weekly_milestones.map((w) => (
            <option key={w.week_number} value={String(w.week_number)}>
              Week {w.week_number} ({w.completed_tasks}/{w.total_tasks})
            </option>
          ))}
        </select>

        <div className="flex gap-1.5">
          {[
            { key: "all", label: "All Tasks" },
            { key: "pending", label: "Pending" },
            { key: "completed", label: "Completed" },
          ].map((opt) => (
            <button
              key={opt.key}
              type="button"
              onClick={() => setStatusFilter(opt.key)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                statusFilter === opt.key
                  ? "bg-indigo-600 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {filteredWeeks.length === 0 ? (
        <EmptyState
          icon={CalendarCheck}
          title="No Matching Tasks"
          description="Try changing your week or status filter to view other tasks."
          actionLabel="Show All Tasks"
          onAction={() => {
            setSelectedWeek("all");
            setStatusFilter("all");
          }}
        />
      ) : (
        <div className="space-y-4">
          {filteredWeeks.map((week) => (
            <section
              key={week.week_number}
              className="rounded-2xl border border-slate-200 bg-white p-5"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-extrabold text-indigo-700">
                      Week {week.week_number}
                    </span>
                    <SkillBadge label={week.phase} />
                  </div>
                  <p className="mt-1 text-sm font-semibold text-slate-900">Goal: {week.goal}</p>
                </div>
                <span className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700 tabular-nums">
                  <Clock className="h-3.5 w-3.5" /> {week.total_hours} hrs est.
                </span>
              </div>

              <div className="mt-3 divide-y divide-slate-100">
                {week.tasks.map((task) => (
                  <div
                    key={task.id}
                    className="flex flex-wrap items-center justify-between gap-4 py-3.5"
                  >
                    <button
                      type="button"
                      disabled={updatingId === task.id}
                      onClick={() => toggleTask(task)}
                      className="flex flex-1 items-start gap-3 text-left disabled:opacity-60"
                    >
                      {task.completed ? (
                        <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
                      ) : (
                        <Circle className="mt-0.5 h-5 w-5 shrink-0 text-slate-400 hover:text-indigo-600" />
                      )}
                      <div>
                        <p
                          className={`text-sm font-semibold ${
                            task.completed ? "text-slate-400 line-through" : "text-slate-900"
                          }`}
                        >
                          {task.title}
                        </p>
                        <p className="mt-0.5 text-xs text-slate-600">{task.practice_exercise}</p>
                      </div>
                    </button>

                    <div className="flex items-center gap-2">
                      <span className="rounded-md bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700 tabular-nums">
                        Day {task.day_number} • {task.estimated_hours}h
                      </span>
                      <SkillBadge label={task.priority} />
                      <button
                        type="button"
                        disabled={updatingId === task.id}
                        onClick={() => toggleTask(task)}
                        className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                          task.completed
                            ? "border border-emerald-200 bg-emerald-50 text-emerald-700 hover:bg-emerald-100"
                            : "bg-indigo-600 text-white hover:bg-indigo-700"
                        }`}
                      >
                        {task.completed ? "Completed" : "Mark Done"}
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
