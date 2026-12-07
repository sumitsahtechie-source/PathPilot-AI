const API_BASE = (import.meta.env.VITE_API_BASE_URL || "/api").replace(/\/+$/, "");

async function request(path, options = {}) {
  const isFormData = options.body instanceof FormData;
  const headers = isFormData
    ? { ...(options.headers || {}) }
    : { "Content-Type": "application/json", ...(options.headers || {}) };

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });
  } catch {
    throw new Error(
      `Unable to reach PathPilot AI API (${API_BASE}). If hosted on Render free tier, wait ~30–60s for the backend to wake up, or verify VITE_API_BASE_URL and CORS_ORIGINS match your frontend URL.`
    );
  }

  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    let message = "Request failed. Please check your inputs and try again.";
    if (typeof data === "object" && data !== null) {
      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail)) {
        message = data.detail
          .map((err) => `${err.loc?.slice(1).join(".") || "field"}: ${err.msg}`)
          .join("; ");
      }
    } else if (typeof data === "string" && data.trim()) {
      message = data;
    }
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }

  return data;
}

export const api = {
  health: () => request("/health"),
  getCareers: () => request("/careers"),
  getCareerDetail: (idOrSlug) => request(`/careers/${idOrSlug}`),
  getSkills: () => request("/skills"),
  listStudents: () => request("/students"),
  getStudent: (studentId) => request(`/students/${studentId}`),
  createStudent: (payload) =>
    request("/students", { method: "POST", body: JSON.stringify(payload) }),
  updateStudent: (studentId, payload) =>
    request(`/students/${studentId}`, { method: "PUT", body: JSON.stringify(payload) }),
  analyzeSkills: (payload) =>
    request("/analyze-skills", { method: "POST", body: JSON.stringify(payload) }),
  generateRoadmap: (payload) =>
    request("/roadmaps/generate", { method: "POST", body: JSON.stringify(payload) }),
  getRoadmap: (roadmapId) => request(`/roadmaps/${roadmapId}`),
  updateProgress: (payload) =>
    request("/progress", { method: "POST", body: JSON.stringify(payload) }),
  getDashboard: (studentId) => request(`/dashboard/${studentId}`),
  getResources: (params = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v) query.set(k, v);
    });
    const qs = query.toString();
    return request(`/resources${qs ? `?${qs}` : ""}`);
  },
  analyzeResume: (file, targetCareerSlug) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("target_career_slug", targetCareerSlug);
    return request("/resume/analyze", { method: "POST", body: formData });
  },
  getSampleResumeBlob: async () => {
    const res = await fetch(`${API_BASE}/resume/sample-pdf`);
    if (!res.ok) throw new Error("Could not fetch sample resume PDF.");
    return res.blob();
  },
  getInternshipReadiness: (studentId) =>
    request(`/internship-readiness${studentId ? `?student_id=${studentId}` : ""}`),
  toggleInternshipItem: (payload) =>
    request("/internship-readiness/toggle", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  compareCareers: (payload) =>
    request("/career/compare", { method: "POST", body: JSON.stringify(payload) }),
};
