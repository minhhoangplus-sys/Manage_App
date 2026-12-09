from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RoleLiteral = Literal["admin", "staff"]
GenderLiteral = Literal["male", "female", "other"]
StudentStatusLiteral = Literal["active", "on_leave", "graduated", "suspended"]


# ---------- Auth & User Schemas ----------

class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=120)


class UserRegister(UserBase):
    password: str = Field(min_length=6, max_length=128)


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=128)
    role: RoleLiteral = "staff"
    is_active: bool = True


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    password: str | None = Field(default=None, min_length=6, max_length=128)
    role: RoleLiteral | None = None
    is_active: bool | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Class Schemas ----------

class ClassBase(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=120)
    department: str = Field(min_length=2, max_length=100)
    advisor_name: str | None = Field(default=None, max_length=120)
    academic_year: str = Field(min_length=4, max_length=20)
    capacity: int = Field(default=40, ge=1, le=500)


class ClassCreate(ClassBase):
    pass


class ClassUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=2, max_length=30)
    name: str | None = Field(default=None, min_length=2, max_length=120)
    department: str | None = Field(default=None, min_length=2, max_length=100)
    advisor_name: str | None = Field(default=None, max_length=120)
    academic_year: str | None = Field(default=None, min_length=4, max_length=20)
    capacity: int | None = Field(default=None, ge=1, le=500)


class ClassOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    department: str
    advisor_name: str | None
    academic_year: str
    capacity: int
    student_count: int = 0
    created_at: datetime


# ---------- Student Schemas ----------

class StudentBase(BaseModel):
    student_code: str = Field(min_length=2, max_length=30)
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    date_of_birth: date | None = None
    gender: GenderLiteral = "other"
    gpa: float = Field(default=0.0, ge=0.0, le=4.0)
    status: StudentStatusLiteral = "active"
    notes: str | None = Field(default=None, max_length=1000)
    class_id: int | None = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    student_code: str | None = Field(default=None, min_length=2, max_length=30)
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    date_of_birth: date | None = None
    gender: GenderLiteral | None = None
    gpa: float | None = Field(default=None, ge=0.0, le=4.0)
    status: StudentStatusLiteral | None = None
    notes: str | None = Field(default=None, max_length=1000)
    class_id: int | None = None


class StudentClassBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_code: str
    full_name: str
    email: str
    phone: str | None
    date_of_birth: date | None
    gender: str
    gpa: float
    status: str
    notes: str | None
    class_id: int | None
    classroom: StudentClassBrief | None = None
    created_by: int | None
    created_at: datetime
    updated_at: datetime


class PaginatedStudents(BaseModel):
    items: list[StudentOut]
    total: int
    page: int
    page_size: int
    total_pages: int


# ---------- Dashboard Schemas ----------

class ClassDistributionItem(BaseModel):
    class_id: int
    code: str
    name: str
    student_count: int
    capacity: int


class DashboardStats(BaseModel):
    total_students: int
    active_students: int
    total_classes: int
    total_users: int
    average_gpa: float
    status_breakdown: dict[str, int]
    class_distribution: list[ClassDistributionItem]
    recent_students: list[StudentOut]
