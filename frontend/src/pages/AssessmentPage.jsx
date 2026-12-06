import React, { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { CheckCircle2, ClipboardList, Sparkles, AlertCircle } from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import LoadingSpinner from "../components/LoadingSpinner";

const PROFICIENCY_OPTIONS = [
  { value: 1, label: "Beginner" },
  { value: 2, label: "Intermediate" },
  { value: 3, label: "Advanced" },
  { value: 4, label: "Expert" },
];

const ACADEMIC_YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate"];
const LEARNING_STYLES = [
  { value: "hands-on", label: "Hands-on Coding & Mini-Builds" },
  { value: "structured", label: "Structured Step-by-Step Modules" },
  { value: "visual", label: "Visual Walkthroughs & Diagrams" },
  { value: "reading", label: "Official Docs & Deep Reading" },
];

export default function AssessmentPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const {
    careers,
    skillsCatalog,
    activeStudent,
    bootstrapping,
    selectStudentById,
    loadRoadmap,
    showToast,
  } = useStudent();

  const initialCareer = searchParams.get("career") || activeStudent?.target_career_slug || "ai-ml-engineer";

  const [form, setForm] = useState({
    name: "",
    degree: "B.Tech",
    branch: "Computer Science & Engineering",
    academic_year: "3rd Year",
    target_career_slug: initialCareer,
    daily_hours: 2.5,
    learning_style: "hands-on",
    timeline_weeks: 12,
  });

  // Map of skill_slug -> proficiency_level (1..4)
  const [selectedSkills, setSelectedSkills] = useState({});
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const paramCareer = searchParams.get("career");
    if (paramCareer) {
      setForm((prev) => ({ ...prev, target_career_slug: paramCareer }));
    }
  }, [searchParams]);

  const prefillFromActive = () => {
    if (!activeStudent) return;
    setForm({
      name: activeStudent.name.replace(" (Sample Demo)", ""),
      degree: activeStudent.degree,
      branch: activeStudent.branch,
      academic_year: activeStudent.academic_year,
      target_career_slug: activeStudent.target_career_slug,
      daily_hours: activeStudent.daily_hours,
      learning_style: activeStudent.learning_style,
      timeline_weeks: activeStudent.timeline_weeks,
    });
    const map = {};
    activeStudent.skills.forEach((s) => {
      map[s.skill_slug] = s.proficiency_level;
    });
    setSelectedSkills(map);
    showToast("Pre-filled form from active student profile.", "success");
  };

  const skillsByCategory = useMemo(() => {
    const grouped = {};
    skillsCatalog.forEach((sk) => {
      if (!grouped[sk.category]) grouped[sk.category] = [];
      grouped[sk.category].push(sk);
    });
    return grouped;
  }, [skillsCatalog]);

  const toggleSkill = (slug) => {
    setSelectedSkills((prev) => {
      const next = { ...prev };
      if (next[slug]) {
        delete next[slug];
      } else {
        next[slug] = 1;
      }
      return next;
    });
  };

  const setSkillLevel = (slug, level) => {
    setSelectedSkills((prev) => ({ ...prev, [slug]: Number(level) }));
  };

  const validate = () => {
    const nextErrors = {};
    if (!form.name.trim() || form.name.trim().length < 2) {
      nextErrors.name = "Please enter your name (at least 2 characters).";
    }
    if (!form.degree.trim() || form.degree.trim().length < 2) {
      nextErrors.degree = "Please enter your degree (e.g., B.Tech, B.Sc, BCA).";
    }
    if (!form.branch.trim() || form.branch.trim().length < 2) {
      nextErrors.branch = "Please enter your branch or major.";
    }
    const hrs = Number(form.daily_hours);
    if (Number.isNaN(hrs) || hrs < 0.5 || hrs > 12) {
      nextErrors.daily_hours = "Daily study hours must be between 0.5 and 12 hours.";
    }
    const weeks = Number(form.timeline_weeks);
    if (!Number.isInteger(weeks) || weeks < 4 || weeks > 52) {
      nextErrors.timeline_weeks = "Preparation timeline must be a whole number between 4 and 52 weeks.";
    }
    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) {
      showToast("Please fix the highlighted validation errors.", "error");
      return;
    }

    setSubmitting(true);
    try {
      const skillsPayload = Object.entries(selectedSkills).map(([skill_slug, proficiency_level]) => ({
        skill_slug,
        proficiency_level,
      }));

      const created = await api.createStudent({
        name: form.name.trim(),
        degree: form.degree.trim(),
        branch: form.branch.trim(),
        academic_year: form.academic_year,
        target_career_slug: form.target_career_slug,
        daily_hours: Number(form.daily_hours),
        learning_style: form.learning_style,
        timeline_weeks: Number(form.timeline_weeks),
        skills: skillsPayload,
      });

      const roadmap = await api.generateRoadmap({ student_id: created.id });
      await selectStudentById(created.id);
      await loadRoadmap(roadmap.id);
      showToast("Assessment saved and personalized roadmap generated!", "success");
      navigate("/skill-gap");
    } catch (err) {
      showToast(err.message || "Failed to save assessment.", "error");
    } finally {
      setSubmitting(false);
    }
  };

  if (bootstrapping) {
    return <LoadingSpinner label="Loading career and skill catalog..." />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <ClipboardList className="h-6 w-6 text-indigo-600" />
            Student Career &amp; Skill Assessment
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Tell PathPilot AI your background, current skill levels, and weekly study capacity to
            generate an explainable gap analysis and adaptive roadmap.
          </p>
        </div>

        {activeStudent && (
          <button
            type="button"
            onClick={prefillFromActive}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Sparkles className="h-3.5 w-3.5 text-indigo-600" />
            Copy Active Profile Into Form
          </button>
        )}
      </div>

      <form onSubmit={handleSubmit} noValidate className="space-y-6">
        {/* Profile Details */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <h2 className="text-base font-bold text-slate-900">1. Academic Profile &amp; Goal</h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <label htmlFor="student-name" className="block text-xs font-semibold text-slate-700">
                Full Name *
              </label>
              <input
                id="student-name"
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="e.g., Ananya Verma"
                className={`mt-1.5 w-full rounded-xl border px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  errors.name ? "border-rose-400 bg-rose-50" : "border-slate-300"
                }`}
              />
              {errors.name && (
                <p className="mt-1 flex items-center gap-1 text-xs text-rose-600">
                  <AlertCircle className="h-3.5 w-3.5" /> {errors.name}
                </p>
              )}
            </div>

            <div>
              <label htmlFor="student-degree" className="block text-xs font-semibold text-slate-700">
                Degree *
              </label>
              <input
                id="student-degree"
                type="text"
                value={form.degree}
                onChange={(e) => setForm({ ...form, degree: e.target.value })}
                placeholder="e.g., B.Tech, BCA, B.Sc"
                className={`mt-1.5 w-full rounded-xl border px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  errors.degree ? "border-rose-400 bg-rose-50" : "border-slate-300"
                }`}
              />
              {errors.degree && <p className="mt-1 text-xs text-rose-600">{errors.degree}</p>}
            </div>

            <div>
              <label htmlFor="student-branch" className="block text-xs font-semibold text-slate-700">
                Branch / Major *
              </label>
              <input
                id="student-branch"
                type="text"
                value={form.branch}
                onChange={(e) => setForm({ ...form, branch: e.target.value })}
                placeholder="e.g., Computer Science"
                className={`mt-1.5 w-full rounded-xl border px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  errors.branch ? "border-rose-400 bg-rose-50" : "border-slate-300"
                }`}
              />
              {errors.branch && <p className="mt-1 text-xs text-rose-600">{errors.branch}</p>}
            </div>

            <div>
              <label htmlFor="academic-year" className="block text-xs font-semibold text-slate-700">
                Academic Year
              </label>
              <select
                id="academic-year"
                value={form.academic_year}
                onChange={(e) => setForm({ ...form, academic_year: e.target.value })}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {ACADEMIC_YEARS.map((yr) => (
                  <option key={yr} value={yr}>
                    {yr}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="target-career" className="block text-xs font-semibold text-slate-700">
                Target Career Path *
              </label>
              <select
                id="target-career"
                value={form.target_career_slug}
                onChange={(e) => setForm({ ...form, target_career_slug: e.target.value })}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {careers.map((c) => (
                  <option key={c.slug} value={c.slug}>
                    {c.title}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="learning-style" className="block text-xs font-semibold text-slate-700">
                Preferred Learning Style
              </label>
              <select
                id="learning-style"
                value={form.learning_style}
                onChange={(e) => setForm({ ...form, learning_style: e.target.value })}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {LEARNING_STYLES.map((st) => (
                  <option key={st.value} value={st.value}>
                    {st.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="daily-hours" className="block text-xs font-semibold text-slate-700">
                Daily Available Study Hours (0.5 – 12)
              </label>
              <input
                id="daily-hours"
                type="number"
                step="0.5"
                min="0.5"
                max="12"
                value={form.daily_hours}
                onChange={(e) => setForm({ ...form, daily_hours: e.target.value })}
                className={`mt-1.5 w-full rounded-xl border px-3.5 py-2 text-sm tabular-nums focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  errors.daily_hours ? "border-rose-400 bg-rose-50" : "border-slate-300"
                }`}
              />
              {errors.daily_hours && (
                <p className="mt-1 text-xs text-rose-600">{errors.daily_hours}</p>
              )}
            </div>

            <div>
              <label htmlFor="timeline-weeks" className="block text-xs font-semibold text-slate-700">
                Preparation Timeline (Weeks: 4 – 52)
              </label>
              <input
                id="timeline-weeks"
                type="number"
                min="4"
                max="52"
                value={form.timeline_weeks}
                onChange={(e) => setForm({ ...form, timeline_weeks: e.target.value })}
                className={`mt-1.5 w-full rounded-xl border px-3.5 py-2 text-sm tabular-nums focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  errors.timeline_weeks ? "border-rose-400 bg-rose-50" : "border-slate-300"
                }`}
              />
              {errors.timeline_weeks && (
                <p className="mt-1 text-xs text-rose-600">{errors.timeline_weeks}</p>
              )}
            </div>
          </div>
        </div>

        {/* Skills & Proficiency Selector */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-bold text-slate-900">
                2. Current Skills &amp; Proficiency Levels
              </h2>
              <p className="text-xs text-slate-600">
                Select every skill you already know and set your current proficiency. Unselected skills
                will be evaluated as missing gaps if required by your target career.
              </p>
            </div>
            <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
              {Object.keys(selectedSkills).length} skills selected
            </span>
          </div>

          <div className="mt-5 space-y-6">
            {Object.entries(skillsByCategory).map(([category, items]) => (
              <div key={category}>
                <h3 className="mb-2.5 text-xs font-bold uppercase tracking-wider text-slate-500">
                  {category}
                </h3>
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {items.map((skill) => {
                    const activeLevel = selectedSkills[skill.slug];
                    const isSelected = Boolean(activeLevel);
                    return (
                      <div
                        key={skill.slug}
                        className={`rounded-xl border p-3.5 transition ${
                          isSelected
                            ? "border-indigo-300 bg-indigo-50/40"
                            : "border-slate-200 bg-white hover:border-slate-300"
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <label className="flex cursor-pointer items-start gap-2.5">
                            <input
                              type="checkbox"
                              checked={isSelected}
                              onChange={() => toggleSkill(skill.slug)}
                              className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                            />
                            <div>
                              <span className="block text-sm font-semibold text-slate-900">
                                {skill.name}
                              </span>
                              <span className="block text-xs text-slate-500">
                                ~{skill.base_learning_hours} base hrs
                              </span>
                            </div>
                          </label>
                        </div>

                        {isSelected && (
                          <div className="mt-3 flex items-center justify-between gap-2 border-t border-indigo-100 pt-2.5">
                            <span className="text-[11px] font-semibold text-indigo-700">
                              Proficiency:
                            </span>
                            <select
                              aria-label={`${skill.name} proficiency level`}
                              value={activeLevel}
                              onChange={(e) => setSkillLevel(skill.slug, e.target.value)}
                              className="rounded-lg border border-indigo-200 bg-white px-2 py-1 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                              {PROFICIENCY_OPTIONS.map((opt) => (
                                <option key={opt.value} value={opt.value}>
                                  {opt.label}
                                </option>
                              ))}
                            </select>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-end gap-3">
          <button
            type="submit"
            disabled={submitting}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50"
          >
            <CheckCircle2 className="h-4 w-4" />
            {submitting
              ? "Analyzing Skills & Generating Roadmap..."
              : "Save Assessment & Run Skill-Gap Analysis"}
          </button>
        </div>
      </form>
    </div>
  );
}
