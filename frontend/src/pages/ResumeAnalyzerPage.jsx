import React, { useEffect, useState } from "react";
import {
  FileText,
  UploadCloud,
  CheckCircle2,
  XCircle,
  Sparkles,
  AlertCircle,
  ShieldCheck,
} from "lucide-react";
import { api } from "../api/client";
import { useStudent } from "../context/StudentContext";
import SkillBadge from "../components/SkillBadge";

const MAX_SIZE_BYTES = 5 * 1024 * 1024;

export default function ResumeAnalyzerPage() {
  const { careers, activeStudent, showToast } = useStudent();
  const [targetCareer, setTargetCareer] = useState(
    activeStudent?.target_career_slug || "ai-ml-engineer"
  );
  const [selectedFile, setSelectedFile] = useState(null);
  const [fileError, setFileError] = useState("");
  const [isDragging, setIsDragging] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (activeStudent?.target_career_slug) {
      setTargetCareer(activeStudent.target_career_slug);
    }
  }, [activeStudent?.target_career_slug]);

  const validateAndSetFile = (file) => {
    setFileError("");
    if (!file) return false;
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setFileError("Invalid file type. Only PDF (.pdf) resumes are supported.");
      setSelectedFile(null);
      return false;
    }
    if (file.size === 0) {
      setFileError("The selected PDF file is empty.");
      setSelectedFile(null);
      return false;
    }
    if (file.size > MAX_SIZE_BYTES) {
      setFileError("File size exceeds the 5 MB limit.");
      setSelectedFile(null);
      return false;
    }
    setSelectedFile(file);
    return true;
  };

  const handleUploadAnalyze = async (e) => {
    e.preventDefault();
    if (!selectedFile) {
      setFileError("Please select a PDF resume or test with our Sample Resume PDF.");
      return;
    }
    setAnalyzing(true);
    setFileError("");
    try {
      const data = await api.analyzeResume(selectedFile, targetCareer);
      setResult(data);
      showToast("Resume analyzed successfully (file not stored on server).", "success");
    } catch (err) {
      setFileError(err.message || "Failed to analyze resume.");
      showToast(err.message || "Resume analysis failed.", "error");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleSampleResumeTest = async () => {
    setAnalyzing(true);
    setFileError("");
    try {
      const blob = await api.getSampleResumeBlob();
      const sampleFile = new File([blob], "sample_student_resume.pdf", {
        type: "application/pdf",
      });
      setSelectedFile(sampleFile);
      const data = await api.analyzeResume(sampleFile, targetCareer);
      setResult(data);
      showToast("Analyzed sample student resume PDF!", "success");
    } catch (err) {
      setFileError(err.message || "Failed to analyze sample resume.");
      showToast(err.message || "Sample resume test failed.", "error");
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2.5 text-2xl font-bold text-slate-900">
            <FileText className="h-6 w-6 text-indigo-600" />
            PDF Resume Skill Analyzer
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Extract detected skills from your PDF resume, benchmark against your target role, and
            spot missing keywords.
          </p>
        </div>

        <button
          type="button"
          onClick={handleSampleResumeTest}
          disabled={analyzing}
          className="inline-flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4" />
          Test With Sample Student Resume PDF
        </button>
      </div>

      {/* Upload Form */}
      <form
        onSubmit={handleUploadAnalyze}
        className="rounded-2xl border border-slate-200 bg-white p-6 space-y-5"
      >
        <div className="grid gap-4 sm:grid-cols-2 sm:items-end">
          <div>
            <label htmlFor="resume-career" className="block text-xs font-semibold text-slate-700">
              Target Career Benchmark
            </label>
            <select
              id="resume-career"
              value={targetCareer}
              onChange={(e) => setTargetCareer(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-medium"
            >
              {careers.map((c) => (
                <option key={c.slug} value={c.slug}>
                  {c.title}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-3.5 py-2.5 text-xs text-emerald-800">
            <ShieldCheck className="h-4 w-4 shrink-0 text-emerald-600" />
            <span>
              Privacy-first: PDFs are parsed in memory only (max 5 MB) and never saved to disk.
            </span>
          </div>
        </div>

        <label
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setIsDragging(false);
            validateAndSetFile(e.dataTransfer.files?.[0]);
          }}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition ${
            isDragging
              ? "border-indigo-500 bg-indigo-50"
              : "border-slate-300 bg-slate-50 hover:border-indigo-400 hover:bg-indigo-50/30"
          }`}
        >
          <UploadCloud className="h-9 w-9 text-indigo-600" />
          <p className="mt-3 text-sm font-semibold text-slate-900">
            {selectedFile ? selectedFile.name : "Choose a PDF resume to upload"}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {selectedFile
              ? `${(selectedFile.size / 1024).toFixed(1)} KB • Ready to analyze`
              : "Text-selectable .pdf up to 5 MB"}
          </p>
          <input
            type="file"
            accept=".pdf,application/pdf"
            className="hidden"
            onChange={(e) => validateAndSetFile(e.target.files?.[0])}
          />
        </label>

        {fileError && (
          <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-800">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-600" />
            <span>{fileError}</span>
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={analyzing}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-50"
          >
            {analyzing ? "Extracting & Matching Skills..." : "Analyze Resume"}
          </button>
        </div>
      </form>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Summary KPI Strip */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-semibold text-slate-500">Weighted Skill Coverage</p>
              <p className="mt-2 text-3xl font-extrabold tabular-nums text-indigo-600">
                {result.skill_match_summary.weighted_skill_coverage_pct}%
              </p>
              <p className="mt-1 text-xs text-slate-600">
                For {result.target_career_title}
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-semibold text-slate-500">Target Skills Found</p>
              <p className="mt-2 text-3xl font-extrabold tabular-nums text-emerald-600">
                {result.skill_match_summary.target_skills_matched} /{" "}
                {result.skill_match_summary.target_skills_total}
              </p>
              <p className="mt-1 text-xs text-slate-600">
                +{result.skill_match_summary.transferable_extra_skills} extra transferable skills
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-semibold text-slate-500">Missing Required Skills</p>
              <p className="mt-2 text-3xl font-extrabold tabular-nums text-rose-600">
                {result.skill_match_summary.missing_skills_count}
              </p>
              <p className="mt-1 text-xs text-slate-600">High-value keywords to build</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5">
              <p className="text-xs font-semibold text-slate-500">TF-IDF Role Similarity</p>
              <p className="mt-2 text-3xl font-extrabold tabular-nums text-slate-900">
                {result.skill_match_summary.tfidf_text_similarity_pct}%
              </p>
              <p className="mt-1 text-xs text-slate-600">
                {result.extracted_char_count} chars parsed
              </p>
            </div>
          </div>

          {/* Improvements */}
          <div className="rounded-2xl border border-amber-200 bg-amber-50/50 p-6">
            <h2 className="text-base font-bold text-slate-900">Suggested Resume Improvements</h2>
            <ul className="mt-3 space-y-2 text-sm text-slate-700">
              {result.suggested_improvements.map((tip, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-600" />
                  <span>{tip}</span>
                </li>
              ))}
            </ul>
            <p className="mt-3 text-[11px] text-slate-500">{result.extraction_method}</p>
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            {/* Detected Skills */}
            <div className="rounded-2xl border border-slate-200 bg-white p-6">
              <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
                <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                Detected Skills ({result.detected_skills.length})
              </h2>
              <div className="mt-4 space-y-2.5">
                {result.detected_skills.map((sk) => (
                  <div
                    key={sk.skill_slug}
                    className="flex items-center justify-between rounded-xl border border-slate-200 p-3 text-xs"
                  >
                    <div>
                      <span className="font-bold text-slate-900">{sk.skill_name}</span>
                      <span className="ml-2 text-slate-500">({sk.evidence_note})</span>
                    </div>
                    <div className="flex items-center gap-1.5">
                      <SkillBadge
                        label={sk.is_target_career_skill ? "Target Role" : "Transferable"}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Missing Skills */}
            <div className="rounded-2xl border border-slate-200 bg-white p-6">
              <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
                <XCircle className="h-5 w-5 text-rose-600" />
                Missing {result.target_career_title} Skills ({result.missing_skills.length})
              </h2>
              {result.missing_skills.length === 0 ? (
                <p className="mt-4 text-sm text-emerald-700">
                  Every required skill for {result.target_career_title} was detected in your resume!
                </p>
              ) : (
                <div className="mt-4 space-y-2.5">
                  {result.missing_skills.map((sk) => (
                    <div
                      key={sk.skill_slug}
                      className="rounded-xl border border-rose-100 bg-rose-50/40 p-3 text-xs"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-900">{sk.skill_name}</span>
                        <span className="font-semibold text-rose-700">
                          {sk.importance} • weight {sk.weight}/10
                        </span>
                      </div>
                      <p className="mt-1 text-slate-600">{sk.why_required}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
