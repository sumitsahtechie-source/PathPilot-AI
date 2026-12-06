import React, { useEffect, useState } from "react";
import { BookOpen, ExternalLink, Search } from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import LoadingSpinner from "../components/LoadingSpinner";
import EmptyState from "../components/EmptyState";
import SkillBadge from "../components/SkillBadge";

export default function ResourcesPage() {
  const { skillsCatalog, showToast } = useStudent();
  const [resources, setResources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [skillFilter, setSkillFilter] = useState("");
  const [levelFilter, setLevelFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [searchTerm, setSearchTerm] = useState("");

  useEffect(() => {
    let active = true;
    async function fetchResources() {
      setLoading(true);
      try {
        const data = await api.getResources({
          skill: skillFilter,
          level: levelFilter,
          resource_type: typeFilter,
          search: searchTerm,
        });
        if (active) setResources(data);
      } catch (err) {
        if (active) showToast(err.message || "Failed to load resources.", "error");
      } finally {
        if (active) setLoading(false);
      }
    }
    const timer = setTimeout(fetchResources, 150);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [skillFilter, levelFilter, typeFilter, searchTerm, showToast]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
          <BookOpen className="h-6 w-6 text-indigo-600" />
          Learning Resource Library
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Verified official documentation, free structured courses, and coding practice platforms
          organized by skill and level.
        </p>
      </div>

      {/* Filters */}
      <div className="grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search topic, platform..."
            aria-label="Search resources"
            className="w-full rounded-xl border border-slate-300 pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <select
          aria-label="Filter by skill"
          value={skillFilter}
          onChange={(e) => setSkillFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All Skills</option>
          {skillsCatalog.map((sk) => (
            <option key={sk.slug} value={sk.slug}>
              {sk.name}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter by difficulty level"
          value={levelFilter}
          onChange={(e) => setLevelFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All Levels</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Advanced">Advanced</option>
        </select>

        <select
          aria-label="Filter by resource type"
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All Formats</option>
          <option value="Documentation">Documentation</option>
          <option value="Course">Course</option>
          <option value="Practice">Practice Platform</option>
          <option value="Guide">Guide</option>
        </select>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading curated learning resources..." />
      ) : resources.length === 0 ? (
        <EmptyState
          icon={BookOpen}
          title="No Matching Resources"
          description="Try clearing one of your filters to see all available curated documentation and practice links."
          actionLabel="Reset Filters"
          onAction={() => {
            setSkillFilter("");
            setLevelFilter("");
            setTypeFilter("");
            setSearchTerm("");
          }}
        />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {resources.map((res) => (
            <div
              key={res.id}
              className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-indigo-200"
            >
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-bold text-indigo-700">{res.skill_name}</span>
                  <SkillBadge label={res.level} />
                </div>
                <h2 className="mt-2 font-bold text-slate-900">{res.title}</h2>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{res.description}</p>
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
                <div className="flex items-center gap-1.5 text-[11px] font-semibold text-slate-500">
                  <span>{res.platform}</span>
                  <span>•</span>
                  <span>{res.resource_type}</span>
                </div>
                <a
                  href={res.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-800"
                >
                  Open Link
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
