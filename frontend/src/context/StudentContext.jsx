import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "../api/client";

const StudentContext = createContext(null);

const STORAGE_KEY = "pathpilot_active_student_id";

export function StudentProvider({ children }) {
  const [careers, setCareers] = useState([]);
  const [skillsCatalog, setSkillsCatalog] = useState([]);
  const [activeStudent, setActiveStudent] = useState(null);
  const [activeRoadmap, setActiveRoadmap] = useState(null);
  const [bootstrapping, setBootstrapping] = useState(true);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, type = "success") => {
    setToast({ id: Date.now(), message, type });
  }, []);

  const clearToast = useCallback(() => {
    setToast(null);
  }, []);

  const loadRoadmap = useCallback(async (roadmapId) => {
    if (!roadmapId) {
      setActiveRoadmap(null);
      return null;
    }
    const rm = await api.getRoadmap(roadmapId);
    setActiveRoadmap(rm);
    return rm;
  }, []);

  const selectStudentById = useCallback(
    async (studentId) => {
      const student = await api.getStudent(studentId);
      setActiveStudent(student);
      localStorage.setItem(STORAGE_KEY, String(student.id));
      if (student.latest_roadmap_id) {
        await loadRoadmap(student.latest_roadmap_id);
      } else {
        setActiveRoadmap(null);
      }
      return student;
    },
    [loadRoadmap]
  );

  const loadSampleDemoStudent = useCallback(async () => {
    const allStudents = await api.listStudents();
    const sample = allStudents.find((s) => s.is_sample) || allStudents[0];
    if (!sample) {
      throw new Error("No sample student available in database.");
    }
    const loaded = await selectStudentById(sample.id);
    showToast(`Loaded sample student profile: ${loaded.name}`, "success");
    return loaded;
  }, [selectStudentById, showToast]);

  const refreshActiveStudent = useCallback(async () => {
    if (!activeStudent?.id) return null;
    return selectStudentById(activeStudent.id);
  }, [activeStudent?.id, selectStudentById]);

  useEffect(() => {
    let mounted = true;
    async function init() {
      try {
        const [careersData, skillsData, studentsData] = await Promise.all([
          api.getCareers(),
          api.getSkills(),
          api.listStudents(),
        ]);
        if (!mounted) return;
        setCareers(careersData);
        setSkillsCatalog(skillsData);

        const savedId = localStorage.getItem(STORAGE_KEY);
        let match = null;
        if (savedId) {
          try {
            match = await api.getStudent(savedId);
          } catch {
            localStorage.removeItem(STORAGE_KEY);
          }
        }
        if (!match) {
          match = studentsData.find((s) => s.is_sample) || studentsData[0] || null;
        }

        if (match && mounted) {
          setActiveStudent(match);
          localStorage.setItem(STORAGE_KEY, String(match.id));
          if (match.latest_roadmap_id) {
            const rm = await api.getRoadmap(match.latest_roadmap_id);
            if (mounted) setActiveRoadmap(rm);
          }
        }
      } catch (err) {
        if (mounted) {
          showToast(err.message || "Failed to connect to PathPilot AI API.", "error");
        }
      } finally {
        if (mounted) setBootstrapping(false);
      }
    }
    init();
    return () => {
      mounted = false;
    };
  }, [showToast]);

  return (
    <StudentContext.Provider
      value={{
        careers,
        skillsCatalog,
        activeStudent,
        setActiveStudent,
        activeRoadmap,
        setActiveRoadmap,
        bootstrapping,
        toast,
        showToast,
        clearToast,
        selectStudentById,
        loadRoadmap,
        loadSampleDemoStudent,
        refreshActiveStudent,
      }}
    >
      {children}
    </StudentContext.Provider>
  );
}

export function useStudent() {
  const ctx = useContext(StudentContext);
  if (!ctx) {
    throw new Error("useStudent must be used inside StudentProvider");
  }
  return ctx;
}
