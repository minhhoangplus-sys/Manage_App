import math

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Classroom, Student, User
from app.schemas import PaginatedStudents, StudentCreate, StudentOut, StudentUpdate

router = APIRouter(prefix="/api/students", tags=["Students"])


@router.get("", response_model=PaginatedStudents)
def list_students(
    search: str | None = None,
    class_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedStudents:
    filters = []
    if search:
        term = f"%{search.strip()}%"
        filters.append(
            or_(
                Student.student_code.ilike(term),
                Student.full_name.ilike(term),
                Student.email.ilike(term),
                Student.phone.ilike(term),
            )
        )
    if class_id is not None:
        filters.append(Student.class_id == class_id)
    if status_filter:
        filters.append(Student.status == status_filter)

    total = db.scalar(select(func.count(Student.id)).where(*filters)) or 0
    total_pages = max(1, math.ceil(total / page_size))

    query = (
        select(Student)
        .options(joinedload(Student.classroom))
        .where(*filters)
        .order_by(Student.created_at.desc(), Student.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = db.scalars(query).all()
    return PaginatedStudents(
        items=[StudentOut.model_validate(s) for s in items],
        total=int(total),
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{student_id}", response_model=StudentOut)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> StudentOut:
    student = db.scalar(
        select(Student).options(joinedload(Student.classroom)).where(Student.id == student_id)
    )
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return StudentOut.model_validate(student)


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(
    payload: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StudentOut:
    code = payload.student_code.strip().upper()
    email = payload.email.lower()

    existing = db.scalar(
        select(Student).where(or_(Student.student_code == code, Student.email == email))
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student code or email already exists",
        )

    if payload.class_id is not None and db.get(Classroom, payload.class_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Selected class does not exist")

    student = Student(
        student_code=code,
        full_name=payload.full_name.strip(),
        email=email,
        phone=payload.phone.strip() if payload.phone else None,
        date_of_birth=payload.date_of_birth,
        gender=payload.gender,
        gpa=round(payload.gpa, 2),
        status=payload.status,
        notes=payload.notes.strip() if payload.notes else None,
        class_id=payload.class_id,
        created_by=current_user.id,
    )
    db.add(student)
    db.commit()

    created = db.scalar(
        select(Student).options(joinedload(Student.classroom)).where(Student.id == student.id)
    )
    return StudentOut.model_validate(created)


@router.put("/{student_id}", response_model=StudentOut)
def update_student(
    student_id: int,
    payload: StudentUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> StudentOut:
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    data = payload.model_dump(exclude_unset=True)

    if "student_code" in data and data["student_code"] is not None:
        code = data["student_code"].strip().upper()
        conflict = db.scalar(
            select(Student).where(Student.student_code == code, Student.id != student_id)
        )
        if conflict is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Student code already exists")
        student.student_code = code

    if "email" in data and data["email"] is not None:
        email = data["email"].lower()
        conflict = db.scalar(
            select(Student).where(Student.email == email, Student.id != student_id)
        )
        if conflict is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Student email already exists")
        student.email = email

    if "class_id" in data:
        if data["class_id"] is not None and db.get(Classroom, data["class_id"]) is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected class does not exist",
            )
        student.class_id = data["class_id"]

    if "full_name" in data and data["full_name"] is not None:
        student.full_name = data["full_name"].strip()
    if "phone" in data:
        student.phone = data["phone"].strip() if data["phone"] else None
    if "date_of_birth" in data:
        student.date_of_birth = data["date_of_birth"]
    if "gender" in data and data["gender"] is not None:
        student.gender = data["gender"]
    if "gpa" in data and data["gpa"] is not None:
        student.gpa = round(data["gpa"], 2)
    if "status" in data and data["status"] is not None:
        student.status = data["status"]
    if "notes" in data:
        student.notes = data["notes"].strip() if data["notes"] else None

    db.commit()

    updated = db.scalar(
        select(Student).options(joinedload(Student.classroom)).where(Student.id == student_id)
    )
    return StudentOut.model_validate(updated)


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> None:
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    db.delete(student)
    db.commit()
