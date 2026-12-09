"use client";

import { useCallback, useEffect, useState } from "react";
import { BookOpen, Pencil, Plus, Search, Trash2, Users } from "lucide-react";
import { Modal } from "@/components/Modal";
import { apiRequest } from "@/lib/api";
import type { Classroom } from "@/lib/types";

interface ClassFormState {
  code: string;
  name: string;
  department: string;
  advisor_name: string;
  academic_year: string;
  capacity: string;
}

const emptyForm: ClassFormState = {
  code: "",
  name: "",
  department: "",
  advisor_name: "",
  academic_year: "2025-2026",
  capacity: "40",
};

export default function ClassesPage() {
  const [classes, setClasses] = useState<Classroom[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Classroom | null>(null);
  const [form, setForm] = useState<ClassFormState>(emptyForm);
  const [formError, setFormError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const loadClasses = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const qs = search.trim()
        ? `?search=${encodeURIComponent(search.trim())}`
        : "";
      const data = await apiRequest<Classroom[]>(`/api/classes${qs}`);
      setClasses(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load classes");
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadClasses();
    }, 200);
    return () => clearTimeout(timer);
  }, [loadClasses]);

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setFormError(null);
    setModalOpen(true);
  };

  const openEdit = (cls: Classroom) => {
    setEditing(cls);
    setForm({
      code: cls.code,
      name: cls.name,
      department: cls.department,
      advisor_name: cls.advisor_name || "",
      academic_year: cls.academic_year,
      capacity: String(cls.capacity),
    });
    setFormError(null);
    setModalOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setSaving(true);

    const payload = {
      code: form.code,
      name: form.name,
      department: form.department,
      advisor_name: form.advisor_name || null,
      academic_year: form.academic_year,
      capacity: Number(form.capacity) || 40,
    };

    try {
      if (editing) {
        await apiRequest<Classroom>(`/api/classes/${editing.id}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        await apiRequest<Classroom>("/api/classes", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }
      setModalOpen(false);
      await loadClasses();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Failed to save class");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (cls: Classroom) => {
    if (
      !window.confirm(
        `Delete class ${cls.code} (${cls.name})? Assigned students will become unassigned.`
      )
    ) {
      return;
    }
    try {
      await apiRequest<void>(`/api/classes/${cls.id}`, { method: "DELETE" });
      await loadClasses();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete class");
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Classes</h1>
          <p className="text-sm text-slate-500">
            Organize cohorts, advisors, departments, and enrollment capacity
          </p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2.5 text-sm font-medium transition-colors self-start sm:self-auto"
        >
          <Plus className="h-4 w-4" />
          Add Class
        </button>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm max-w-md relative">
        <Search className="h-4 w-4 text-slate-400 absolute left-7 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search classes by code, name, or advisor..."
          className="w-full pl-9 pr-3 py-2 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
      </div>

      {error && (
        <div className="rounded-lg bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-slate-500">Loading classes...</p>
      ) : classes.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-slate-500 text-sm">
          No classes found.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {classes.map((cls) => {
            const pct = Math.min(
              100,
              Math.round((cls.student_count / Math.max(1, cls.capacity)) * 100)
            );
            return (
              <div
                key={cls.id}
                className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-start justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2.5">
                      <div className="h-9 w-9 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0">
                        <BookOpen className="h-4 w-4" />
                      </div>
                      <div>
                        <span className="font-mono text-xs font-semibold text-indigo-600">
                          {cls.code}
                        </span>
                        <h3 className="font-semibold text-slate-900 leading-snug">
                          {cls.name}
                        </h3>
                      </div>
                    </div>
                    <div className="flex items-center gap-1">
                      <button
                        onClick={() => openEdit(cls)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-indigo-600 hover:bg-indigo-50"
                        title="Edit class"
                      >
                        <Pencil className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(cls)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                        title="Delete class"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>

                  <dl className="text-xs text-slate-600 space-y-1.5 mb-4">
                    <div className="flex justify-between">
                      <dt className="text-slate-400">Department</dt>
                      <dd className="font-medium text-slate-700">{cls.department}</dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-slate-400">Advisor</dt>
                      <dd className="font-medium text-slate-700">
                        {cls.advisor_name || "Unassigned"}
                      </dd>
                    </div>
                    <div className="flex justify-between">
                      <dt className="text-slate-400">Academic Year</dt>
                      <dd className="font-medium text-slate-700">{cls.academic_year}</dd>
                    </div>
                  </dl>
                </div>

                <div className="pt-3 border-t border-slate-100">
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <span className="inline-flex items-center gap-1.5 text-slate-600 font-medium">
                      <Users className="h-3.5 w-3.5 text-indigo-500" />
                      Enrolled
                    </span>
                    <span className="font-semibold text-slate-800">
                      {cls.student_count} / {cls.capacity}
                    </span>
                  </div>
                  <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-indigo-500 rounded-full"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <Modal
        open={modalOpen}
        title={editing ? "Edit Class" : "Add New Class"}
        onClose={() => setModalOpen(false)}
      >
        {formError && (
          <div className="mb-4 rounded-lg bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-sm text-rose-700">
            {formError}
          </div>
        )}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Class Code *
              </label>
              <input
                type="text"
                required
                value={form.code}
                onChange={(e) => setForm({ ...form, code: e.target.value })}
                placeholder="CS-2026B"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Academic Year *
              </label>
              <input
                type="text"
                required
                value={form.academic_year}
                onChange={(e) => setForm({ ...form, academic_year: e.target.value })}
                placeholder="2025-2026"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Class Name *
            </label>
            <input
              type="text"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Computer Science K26-B"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Department *
              </label>
              <input
                type="text"
                required
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
                placeholder="Computer Science"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Capacity *
              </label>
              <input
                type="number"
                required
                min={1}
                max={500}
                value={form.capacity}
                onChange={(e) => setForm({ ...form, capacity: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Advisor Name
            </label>
            <input
              type="text"
              value={form.advisor_name}
              onChange={(e) => setForm({ ...form, advisor_name: e.target.value })}
              placeholder="Dr. Tran Van Khoa"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setModalOpen(false)}
              className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white text-sm font-medium"
            >
              {saving ? "Saving..." : editing ? "Save Changes" : "Create Class"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
