import React, { Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { StudentProvider } from "./context/StudentContext";
import Layout from "./components/Layout";
import LoadingSpinner from "./components/LoadingSpinner";
import LandingPage from "./pages/LandingPage";

const AssessmentPage = lazy(() => import("./pages/AssessmentPage"));
const SkillGapPage = lazy(() => import("./pages/SkillGapPage"));
const RoadmapPage = lazy(() => import("./pages/RoadmapPage"));
const PlannerPage = lazy(() => import("./pages/PlannerPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const ResourcesPage = lazy(() => import("./pages/ResourcesPage"));
const ResumeAnalyzerPage = lazy(() => import("./pages/ResumeAnalyzerPage"));
const InternshipReadinessPage = lazy(() => import("./pages/InternshipReadinessPage"));
const CareerComparePage = lazy(() => import("./pages/CareerComparePage"));

export default function App() {
  return (
    <BrowserRouter>
      <StudentProvider>
        <Layout>
          <Suspense fallback={<LoadingSpinner label="Loading page..." />}>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/assessment" element={<AssessmentPage />} />
              <Route path="/skill-gap" element={<SkillGapPage />} />
              <Route path="/roadmap" element={<RoadmapPage />} />
              <Route path="/planner" element={<PlannerPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/resources" element={<ResourcesPage />} />
              <Route path="/resume" element={<ResumeAnalyzerPage />} />
              <Route path="/internship-readiness" element={<InternshipReadinessPage />} />
              <Route path="/compare" element={<CareerComparePage />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </Layout>
      </StudentProvider>
    </BrowserRouter>
  );
}
