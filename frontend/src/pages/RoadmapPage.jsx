import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Map,
  Clock,
  RefreshCw,
  CheckCircle2,
  Circle,
  ExternalLink,
  FolderGit2,
  CalendarCheck,
} from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import SkillBadge from "../components/SkillBadge";

export default function RoadmapPage() {
  const {
    activeStudent,
    activeRoadmap,
    setActiveRoadmap,
    careers,
    loadRoadmap,
    refreshActiveStudent,
    showToast,
  } = useStudent();

  const [regenerating, setRegenerating] = useState(false);
  const [customHours, setCustomHours] = useState(activeStudent?.daily_hours || 2.5);
  const [customWeeks, setCustomWeeks] = useState(activeStudent?.timeline_weeks || 12);
  const [customCareer, setCustomCareer] = useState(activeStudent?.target_career_slug || "ai-ml-engineer");

  useEffect(() => {
    if (activeStudent) {
      setCustomHours(activeStudent.daily_hours);
      setCustomWeeks(activeStudent.timeline_weeks);
      setCustomCareer(activeStudent.target_career_slug);
    }
  }, [activeStudent]);

  if (!activeStudent) {
    return (
      <EmptyState
        icon={Map}
        title="No Student Profile Loaded"
        description="Complete the assessment or load the sample student to generate a dependency-aware personalized career roadmap."
        actionLabel="Start Assessment"
        actionTo="/assessment"
      />
    );
  }

  const handleRegenerate = async (e) => {
    e.preventDefault();
    const hoursNum = Number(customHours);
    const weeksNum = Number(customWeeks);
    if (Number.isNaN(hoursNum) || hoursNum < 0.5 || hoursNum > 12) {
      showToast("Daily study hours must be between 0.5 and 12.", "error");
      return;
    }
    if (!Number.isInteger(weeksNum) || weeksNum < 4 || weeksNum > 52) {
      showToast("Timeline must be a whole number of weeks between 4 and 52.", "error");
      return;
    }
    setRegenerating(true);
    try {
      const rm = await api.generateRoadmap({
        student_id: activeStudent.id,
        target_career_slug: customCareer,
        daily_hours: Number(customHours),
        timeline_weeks: Number(customWeeks),
      });
      setActiveRoadmap(rm);
      await refreshActiveStudent();
      showToast("Generated updated personalized roadmap!", "success");
    } catch (err) {
      showToast(err.message || "Could not generate roadmap.", "error");
    } finally {
      setRegenerating(false);
    }
  };

  const handleToggleTask = async (task) => {
    try {
      await api.updateProgress({
        student_id: activeStudent.id,
        roadmap_id: activeRoadmap.id,
        task_id: task.id,
        completed: !task.completed,
      });
      await loadRoadmap(activeRoadmap.id);
      showToast(
        !task.completed ? `Marked "${task.title}" completed!` : `Marked "${task.title}" pending.`,
        "success"
      );
    } catch (err) {
      showToast(err.message || "Failed to update task progress.", "error");
    }
  };

  if (!activeRoadmap) {
    return (
      <div className="space-y-6">
        <EmptyState
          icon={Map}
          title="Generate Your Career Roadmap"
          description="Click below to build a Beginner-to-Advanced weekly learning plan adapted to your skills and daily study hours."
          actionLabel={regenerating ? "Generating..." : "Generate Personalized Roadmap"}
          onAction={() =>
            handleRegenerate({
              preventDefault: () => {},
            })
          }
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <Map className="h-6 w-6 text-indigo-600" />
            {activeRoadmap.title}
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Adapted for <strong className="text-slate-900">{activeRoadmap.student_name}</strong> •{" "}
            <span className="tabular-nums">{activeRoadmap.daily_hours} hrs/day</span> •{" "}
            <span className="tabular-nums">{activeRoadmap.total_estimated_hours} total est. hrs</span>
          </p>
        </div>

        <Link
          to="/planner"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
        >
          <CalendarCheck className="h-4 w-4" />
          Open Weekly Planner
        </Link>
      </div>

      {/* Adapt Parameters Bar */}
      <form
        onSubmit={handleRegenerate}
        className="grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 sm:grid-cols-4 sm:items-end"
      >
        <div>
          <label className="block text-xs font-semibold text-slate-600">Career Track</label>
          <select
            value={customCareer}
            onChange={(e) => setCustomCareer(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            {careers.map((c) => (
              <option key={c.slug} value={c.slug}>
                {c.title}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600">Daily Study Hours</label>
          <input
            type="number"
            step="0.5"
            min="0.5"
            max="12"
            value={customHours}
            onChange={(e) => setCustomHours(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm tabular-nums"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600">Timeline (Weeks)</label>
          <input
            type="number"
            min="4"
            max="52"
            value={customWeeks}
            onChange={(e) => setCustomWeeks(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm tabular-nums"
          />
        </div>
        <button
          type="submit"
          disabled={regenerating}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-700 hover:bg-indigo-100 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${regenerating ? "animate-spin" : ""}`} />
          {regenerating ? "Adapting..." : "Adapt Roadmap"}
        </button>
      </form>

      {/* Pacing & Schedule Feasibility Note */}
      {activeRoadmap.pace_note && (
        <div className="rounded-2xl border border-indigo-200 bg-indigo-50/60 px-5 py-3.5 text-sm font-medium text-slate-800">
          <span className="font-bold text-indigo-700">Schedule Adaptation: </span>
          {activeRoadmap.pace_note}
        </div>
      )}

      {/* Progress Summary Strip */}
      <div className="grid gap-4 sm:grid-cols-3">
        {activeRoadmap.phase_summaries.map((phase) => (
          <div key={phase.phase} className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="flex items-center justify-between">
              <SkillBadge label={phase.phase} />
              <span className="text-xs font-semibold text-slate-500">
                Weeks {phase.weeks[0]}–{phase.weeks[phase.weeks.length - 1]}
              </span>
            </div>
            <p className="mt-2.5 text-lg font-bold tabular-nums text-slate-900">
              {phase.task_count} tasks • {phase.estimated_hours} hrs
            </p>
          </div>
        ))}
      </div>

      {/* Dependency-Ordered Learning Sequence */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h2 className="text-base font-bold text-slate-900">
          Dependency-Aware Learning Sequence (Prerequisites First)
        </h2>
        <p className="mt-1 text-xs text-slate-600">
          Ordered via topological sorting so foundational prerequisites always come before dependent skills.
        </p>
        <div className="mt-4 flex flex-wrap gap-2.5">
          {activeRoadmap.learning_sequence.map((step) => (
            <div
              key={step.skill_slug}
              className="flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs"
            >
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-indigo-600 text-[11px] font-bold text-white">
                {step.order}
              </span>
              <div>
                <span className="font-bold text-slate-900">{step.skill_name}</span>
                <span className="ml-1.5 text-slate-500">
                  ({step.current_level} → {step.target_level})
                </span>
              </div>
              <SkillBadge label={step.status} />
            </div>
          ))}
        </div>
      </div>

      {/* Recommended Portfolio Projects */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
          <FolderGit2 className="h-5 w-5 text-indigo-600" />
          Recommended Portfolio Projects ({activeRoadmap.career_title})
        </h2>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {activeRoadmap.recommended_projects.map((proj) => (
            <div key={proj.title} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-sm font-bold text-slate-900">{proj.title}</h3>
                <SkillBadge label={proj.difficulty} />
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-600">{proj.description}</p>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {proj.skills.map((sk) => (
                  <span
                    key={sk}
                    className="rounded-md bg-white px-2 py-0.5 text-[11px] font-medium text-slate-700 ring-1 ring-slate-200"
                  >
                    {sk}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Weekly Milestones */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900">Weekly Milestones &amp; Practice Tasks</h2>
          <span className="text-sm font-semibold tabular-nums text-indigo-700">
            {activeRoadmap.completed_tasks} / {activeRoadmap.total_tasks} completed (
            {activeRoadmap.completion_percentage}%)
          </span>
        </div>

        {activeRoadmap.weekly_milestones.map((week) => (
          <div key={week.week_number} className="rounded-2xl border border-slate-200 bg-white p-5">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2.5">
                <span className="rounded-lg bg-indigo-600 px-2.5 py-1 text-xs font-bold text-white">
                  Week {week.week_number}
                </span>
                <SkillBadge label={week.phase} />
                <h3 className="text-sm font-bold text-slate-900">{week.goal}</h3>
              </div>
              <div className="flex items-center gap-3 text-xs text-slate-500">
                <span className="inline-flex items-center gap-1 tabular-nums">
                  <Clock className="h-3.5 w-3.5" /> {week.total_hours} hrs
                </span>
                <span className="font-semibold text-slate-700 tabular-nums">
                  {week.completed_tasks}/{week.total_tasks} done
                </span>
              </div>
            </div>

            <div className="mt-3 space-y-3">
              {week.tasks.map((task) => (
                <div
                  key={task.id}
                  className={`rounded-xl border p-4 transition ${
                    task.completed ? "border-emerald-200 bg-emerald-50/40" : "border-slate-200"
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <button
                      type="button"
                      onClick={() => handleToggleTask(task)}
                      className="flex items-start gap-3 text-left"
                    >
                      {task.completed ? (
                        <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
                      ) : (
                        <Circle className="mt-0.5 h-5 w-5 shrink-0 text-slate-400 hover:text-indigo-600" />
                      )}
                      <div>
                        <span
                          className={`text-sm font-bold ${
                            task.completed ? "text-slate-500 line-through" : "text-slate-900"
                          }`}
                        >
                          {task.title}
                        </span>
                        <p className="mt-1 text-xs text-slate-600">{task.description}</p>
                      </div>
                    </button>

                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                        Day {task.day_number} • {task.estimated_hours}h
                      </span>
                      <SkillBadge label={task.priority} />
                    </div>
                  </div>

                  <div className="mt-2.5 ml-8 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-700">
                    <strong className="text-slate-900">Practice Exercise:</strong>{" "}
                    {task.practice_exercise}
                  </div>

                  {task.resources.length > 0 && (
                    <div className="mt-2.5 ml-8 flex flex-wrap gap-2">
                      {task.resources.map((res) => (
                        <a
                          key={res.id}
                          href={res.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-medium text-indigo-700 hover:border-indigo-300 hover:bg-indigo-50"
                        >
                          {res.title} ({res.level})
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
