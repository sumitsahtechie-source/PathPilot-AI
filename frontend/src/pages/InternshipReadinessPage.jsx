import React, { useEffect, useState } from "react";
import { CheckSquare, CheckCircle2, Circle } from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import LoadingSpinner from "../components/LoadingSpinner";
import SkillBadge from "../components/SkillBadge";

export default function InternshipReadinessPage() {
  const { activeStudent, showToast } = useStudent();
  const [readiness, setReadiness] = useState(null);
  const [loading, setLoading] = useState(true);
  const [togglingKey, setTogglingKey] = useState(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const data = await api.getInternshipReadiness(activeStudent?.id);
        if (active) setReadiness(data);
      } catch (err) {
        if (active) showToast(err.message || "Failed to load checklist.", "error");
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [activeStudent?.id, showToast]);

  const handleToggle = async (item) => {
    if (!activeStudent) {
      showToast("Create or load a student profile to save checklist progress.", "error");
      return;
    }
    setTogglingKey(item.key);
    try {
      const updated = await api.toggleInternshipItem({
        student_id: activeStudent.id,
        item_key: item.key,
        completed: !item.completed,
      });
      setReadiness(updated);
      showToast(
        !item.completed ? "Requirement marked completed!" : "Requirement marked pending.",
        "success"
      );
    } catch (err) {
      showToast(err.message || "Could not update checklist item.", "error");
    } finally {
      setTogglingKey(null);
    }
  };

  if (loading || !readiness) {
    return <LoadingSpinner label="Loading internship readiness checklist..." />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <CheckSquare className="h-6 w-6 text-indigo-600" />
            Internship Readiness Checklist
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Practical pre-application milestones across DSA, Programming, Projects, GitHub, Resume,
            Communication, and Interviews.
          </p>
        </div>

        <div className="rounded-2xl border border-indigo-200 bg-indigo-50 px-5 py-3 text-right">
          <p className="text-xs font-semibold text-indigo-700">Checklist Readiness</p>
          <p className="text-2xl font-extrabold tabular-nums text-indigo-900">
            {readiness.readiness_percentage}%{" "}
            <span className="text-xs font-semibold text-indigo-700">
              ({readiness.completed_items}/{readiness.total_items})
            </span>
          </p>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex items-center justify-between text-xs font-semibold text-slate-700">
          <span>
            {activeStudent
              ? `Saved for ${activeStudent.name}`
              : "Viewing default checklist (create or load a student profile to save checks)"}
          </span>
          <span className="tabular-nums">
            {readiness.total_items - readiness.completed_items} items pending
          </span>
        </div>
        <div className="mt-2.5 h-3 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-emerald-600 transition-all"
            style={{ width: `${readiness.readiness_percentage}%` }}
          />
        </div>
      </div>

      {/* Categorized Checklist */}
      <div className="grid gap-5 lg:grid-cols-2">
        {Object.entries(readiness.categories).map(([category, items]) => (
          <div key={category} className="rounded-2xl border border-slate-200 bg-white p-5">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h2 className="text-sm font-bold text-slate-900">{category}</h2>
              <span className="text-xs font-semibold text-slate-500 tabular-nums">
                {items.filter((i) => i.completed).length}/{items.length} done
              </span>
            </div>

            <div className="mt-3 space-y-3">
              {items.map((item) => (
                <button
                  key={item.key}
                  type="button"
                  disabled={togglingKey === item.key}
                  onClick={() => handleToggle(item)}
                  className={`w-full rounded-xl border p-3.5 text-left transition ${
                    item.completed
                      ? "border-emerald-200 bg-emerald-50/40"
                      : "border-slate-200 hover:border-indigo-200"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-start gap-2.5">
                      {item.completed ? (
                        <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
                      ) : (
                        <Circle className="mt-0.5 h-5 w-5 shrink-0 text-slate-400" />
                      )}
                      <div>
                        <p
                          className={`text-sm font-bold ${
                            item.completed ? "text-slate-500 line-through" : "text-slate-900"
                          }`}
                        >
                          {item.title}
                        </p>
                        <p className="mt-1 text-xs text-slate-600">{item.description}</p>
                        <p className="mt-1.5 text-[11px] font-medium text-indigo-700">
                          Tip: {item.verification_tip}
                        </p>
                      </div>
                    </div>
                    <SkillBadge label={item.priority} />
                  </div>
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
