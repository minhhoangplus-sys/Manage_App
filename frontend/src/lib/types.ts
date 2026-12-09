export type UserRole = "admin" | "staff";
export type Gender = "male" | "female" | "other";
export type StudentStatus = "active" | "on_leave" | "graduated" | "suspended";

export interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Classroom {
  id: number;
  code: string;
  name: string;
  department: string;
  advisor_name: string | null;
  academic_year: string;
  capacity: number;
  student_count: number;
  created_at: string;
}

export interface StudentClassBrief {
  id: number;
  code: string;
  name: string;
}

export interface Student {
  id: number;
  student_code: string;
  full_name: string;
  email: string;
  phone: string | null;
  date_of_birth: string | null;
  gender: Gender;
  gpa: number;
  status: StudentStatus;
  notes: string | null;
  class_id: number | null;
  classroom: StudentClassBrief | null;
  created_by: number | null;
  created_at: string;
  updated_at: string;
}

export interface PaginatedStudents {
  items: Student[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ClassDistributionItem {
  class_id: number;
  code: string;
  name: string;
  student_count: number;
  capacity: number;
}

export interface DashboardStats {
  total_students: number;
  active_students: number;
  total_classes: number;
  total_users: number;
  average_gpa: number;
  status_breakdown: Record<StudentStatus, number>;
  class_distribution: ClassDistributionItem[];
  recent_students: Student[];
}
