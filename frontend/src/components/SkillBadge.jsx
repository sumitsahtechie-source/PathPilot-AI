import React from "react";

const STATUS_STYLES = {
  Strong: "border-emerald-200 bg-emerald-50 text-emerald-700",
  Weak: "border-amber-200 bg-amber-50 text-amber-800",
  Missing: "border-rose-200 bg-rose-50 text-rose-700",
  High: "border-rose-200 bg-rose-50 text-rose-700",
  Medium: "border-amber-200 bg-amber-50 text-amber-800",
  Low: "border-slate-200 bg-slate-100 text-slate-700",
  Completed: "border-emerald-200 bg-emerald-50 text-emerald-700",
  Beginner: "border-sky-200 bg-sky-50 text-sky-700",
  Intermediate: "border-indigo-200 bg-indigo-50 text-indigo-700",
  Advanced: "border-purple-200 bg-purple-50 text-purple-700",
};

export default function SkillBadge({ label }) {
  const style = STATUS_STYLES[label] || "border-slate-200 bg-slate-100 text-slate-700";
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${style}`}
    >
      {label}
    </span>
  );
}
