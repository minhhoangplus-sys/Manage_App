"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Award,
  BookOpen,
  GraduationCap,
  Users,
  ArrowRight,
  CheckCircle2,
} from "lucide-react";
import { apiRequest } from "@/lib/api";
import type { DashboardStats, StudentStatus } from "@/lib/types";

const statusMeta: Record<
  StudentStatus,
  { label: string; badge: string; bar: string }
> = {
  active: {
    label: "Active",
    badge: "bg-emerald-50 text-emerald-700 border-emerald-200",
    bar: "bg-emerald-500",
  },
  on_leave: {
    label: "On Leave",
    badge: "bg-amber-50 text-amber-700 border-amber-200",
    bar: "bg-amber-500",
  },
  graduated: {
    label: "Graduated",
    badge: "bg-indigo-50 text-indigo-700 border-indigo-200",
    bar: "bg-indigo-500",
  },
  suspended: {
    label: "Suspended",
    badge: "bg-rose-50 text-rose-700 border-rose-200",
    bar: "bg-rose-500",
  },
};

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiRequest<DashboardStats>("/api/dashboard/stats")
      .then((data) => {
        if (active) setStats(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load dashboard");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 bg-slate-200 rounded animate-pulse" />
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-white rounded-xl border border-slate-200 animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !stats) {
    return (
      <div className="rounded-xl bg-rose-50 border border-rose-200 p-6 text-rose-700 text-sm">
        {error || "Unable to load statistics."}
      </div>
    );
  }

  const cards = [
    {
      label: "Total Students",
      value: stats.total_students,
      sub: `${stats.active_students} currently active`,
      icon: GraduationCap,
      color: "bg-indigo-50 text-indigo-600",
    },
    {
      label: "Average GPA",
      value: stats.average_gpa.toFixed(2),
      sub: "Out of 4.00 scale",
      icon: Award,
      color: "bg-emerald-50 text-emerald-600",
    },
    {
      label: "Active Classes",
      value: stats.total_classes,
      sub: "Across departments",
      icon: BookOpen,
      color: "bg-sky-50 text-sky-600",
    },
    {
      label: "System Users",
      value: stats.total_users,
      sub: "Admins & academic staff",
      icon: Users,
      color: "bg-violet-50 text-violet-600",
    },
  ];

  const totalForPct = Math.max(1, stats.total_students);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
          <p className="text-sm text-slate-500">
            Overview of students, classes, and academic performance
          </p>
        </div>
        <Link
          href="/students"
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 text-sm font-medium transition-colors self-start sm:self-auto"
        >
          Manage Students
          <ArrowRight className="h-4 w-4" />
        </Link>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium text-slate-500">
                  {card.label}
                </span>
                <div className={`h-9 w-9 rounded-lg flex items-center justify-center ${card.color}`}>
                  <Icon className="h-5 w-5" />
                </div>
              </div>
              <p className="text-2xl font-bold text-slate-900">{card.value}</p>
              <p className="text-xs text-slate-500 mt-1">{card.sub}</p>
            </div>
          );
        })}
      </div>

      {/* Charts / Breakdowns */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900 mb-4">
            Student Status Breakdown
          </h2>
          <div className="space-y-4">
            {(Object.keys(statusMeta) as StudentStatus[]).map((key) => {
              const count = stats.status_breakdown[key] || 0;
              const pct = Math.round((count / totalForPct) * 100);
              const meta = statusMeta[key];
              return (
                <div key={key}>
                  <div className="flex items-center justify-between text-sm mb-1.5">
                    <span className="font-medium text-slate-700">{meta.label}</span>
                    <span className="text-slate-500">
                      {count} ({pct}%)
                    </span>
                  </div>
                  <div className="h-2.5 bg-slate-100 rounded-full overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all ${meta.bar}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">
              Class Enrollment Capacity
            </h2>
            <Link
              href="/classes"
              className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
            >
              View all classes
            </Link>
          </div>
          {stats.class_distribution.length === 0 ? (
            <p className="text-sm text-slate-500">No classes created yet.</p>
          ) : (
            <div className="space-y-4">
              {stats.class_distribution.map((cls) => {
                const pct = Math.min(
                  100,
                  Math.round((cls.student_count / Math.max(1, cls.capacity)) * 100)
                );
                return (
                  <div key={cls.class_id}>
                    <div className="flex items-center justify-between text-sm mb-1.5">
                      <span className="font-medium text-slate-700 truncate pr-2">
                        <span className="font-mono text-xs text-indigo-600 mr-2">
                          {cls.code}
                        </span>
                        {cls.name}
                      </span>
                      <span className="text-slate-500 shrink-0">
                        {cls.student_count} / {cls.capacity}
                      </span>
                    </div>
                    <div className="h-2.5 bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className="h-full rounded-full bg-indigo-500 transition-all"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* Recent Students */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-indigo-600" />
            <h2 className="text-base font-semibold text-slate-900">
              Recently Added Students
            </h2>
          </div>
          <Link
            href="/students"
            className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
          >
            View directory
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase tracking-wider">
              <tr>
                <th className="px-6 py-3">Code</th>
                <th className="px-6 py-3">Student</th>
                <th className="px-6 py-3">Class</th>
                <th className="px-6 py-3">GPA</th>
                <th className="px-6 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {stats.recent_students.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-6 py-8 text-center text-slate-500">
                    No students yet.
                  </td>
                </tr>
              ) : (
                stats.recent_students.map((student) => (
                  <tr key={student.id} className="hover:bg-slate-50/70">
                    <td className="px-6 py-3.5 font-mono text-xs font-semibold text-indigo-700">
                      {student.student_code}
                    </td>
                    <td className="px-6 py-3.5">
                      <p className="font-medium text-slate-900">{student.full_name}</p>
                      <p className="text-xs text-slate-500">{student.email}</p>
                    </td>
                    <td className="px-6 py-3.5 text-slate-600">
                      {student.classroom ? student.classroom.code : "Unassigned"}
                    </td>
                    <td className="px-6 py-3.5 font-semibold text-slate-800">
                      {student.gpa.toFixed(2)}
                    </td>
                    <td className="px-6 py-3.5">
                      <span
                        className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium border ${
                          statusMeta[student.status]?.badge || "bg-slate-100 text-slate-700"
                        }`}
                      >
                        {statusMeta[student.status]?.label || student.status}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
