from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Classroom, Student, User
from app.schemas import ClassCreate, ClassOut, ClassUpdate

router = APIRouter(prefix="/api/classes", tags=["Classes"])


def _to_class_out(classroom: Classroom, student_count: int) -> ClassOut:
    return ClassOut(
        id=classroom.id,
        code=classroom.code,
        name=classroom.name,
        department=classroom.department,
        advisor_name=classroom.advisor_name,
        academic_year=classroom.academic_year,
        capacity=classroom.capacity,
        student_count=student_count,
        created_at=classroom.created_at,
    )


@router.get("", response_model=list[ClassOut])
def list_classes(
    search: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ClassOut]:
    query = (
        select(Classroom, func.count(Student.id).label("student_count"))
        .outerjoin(Student, Student.class_id == Classroom.id)
        .group_by(Classroom.id)
        .order_by(Classroom.code.asc())
    )
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                Classroom.code.ilike(term),
                Classroom.name.ilike(term),
                Classroom.department.ilike(term),
                Classroom.advisor_name.ilike(term),
            )
        )
    rows = db.execute(query).all()
    return [_to_class_out(classroom, int(count)) for classroom, count in rows]


@router.post("", response_model=ClassOut, status_code=status.HTTP_201_CREATED)
def create_class(
    payload: ClassCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ClassOut:
    code = payload.code.strip().upper()
    existing = db.scalar(select(Classroom).where(Classroom.code == code))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Class code already exists",
        )

    classroom = Classroom(
        code=code,
        name=payload.name.strip(),
        department=payload.department.strip(),
        advisor_name=payload.advisor_name.strip() if payload.advisor_name else None,
        academic_year=payload.academic_year.strip(),
        capacity=payload.capacity,
    )
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return _to_class_out(classroom, 0)


@router.put("/{class_id}", response_model=ClassOut)
def update_class(
    class_id: int,
    payload: ClassUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ClassOut:
    classroom = db.get(Classroom, class_id)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

    if payload.code is not None:
        code = payload.code.strip().upper()
        conflict = db.scalar(
            select(Classroom).where(Classroom.code == code, Classroom.id != class_id)
        )
        if conflict is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Class code already exists",
            )
        classroom.code = code

    if payload.name is not None:
        classroom.name = payload.name.strip()
    if payload.department is not None:
        classroom.department = payload.department.strip()
    if payload.advisor_name is not None:
        classroom.advisor_name = payload.advisor_name.strip() or None
    if payload.academic_year is not None:
        classroom.academic_year = payload.academic_year.strip()
    if payload.capacity is not None:
        classroom.capacity = payload.capacity

    db.commit()
    db.refresh(classroom)

    student_count = db.scalar(
        select(func.count(Student.id)).where(Student.class_id == classroom.id)
    )
    return _to_class_out(classroom, int(student_count or 0))


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> None:
    classroom = db.get(Classroom, class_id)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

    db.delete(classroom)
    db.commit()
