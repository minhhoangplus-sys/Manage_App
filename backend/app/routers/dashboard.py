from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Classroom, Student, StudentStatus, User
from app.schemas import ClassDistributionItem, DashboardStats, StudentOut

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> DashboardStats:
    total_students = int(db.scalar(select(func.count(Student.id))) or 0)
    active_students = int(
        db.scalar(
            select(func.count(Student.id)).where(Student.status == StudentStatus.ACTIVE.value)
        )
        or 0
    )
    total_classes = int(db.scalar(select(func.count(Classroom.id))) or 0)
    total_users = int(db.scalar(select(func.count(User.id))) or 0)
    avg_gpa = float(db.scalar(select(func.avg(Student.gpa))) or 0.0)

    status_rows = db.execute(
        select(Student.status, func.count(Student.id)).group_by(Student.status)
    ).all()
    status_breakdown = {s.value: 0 for s in StudentStatus}
    for status_key, count in status_rows:
        status_breakdown[status_key] = int(count)

    class_rows = db.execute(
        select(
            Classroom.id,
            Classroom.code,
            Classroom.name,
            Classroom.capacity,
            func.count(Student.id).label("student_count"),
        )
        .outerjoin(Student, Student.class_id == Classroom.id)
        .group_by(Classroom.id)
        .order_by(Classroom.code.asc())
    ).all()

    class_distribution = [
        ClassDistributionItem(
            class_id=row.id,
            code=row.code,
            name=row.name,
            capacity=row.capacity,
            student_count=int(row.student_count),
        )
        for row in class_rows
    ]

    recent = db.scalars(
        select(Student)
        .options(joinedload(Student.classroom))
        .order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
    ).all()

    return DashboardStats(
        total_students=total_students,
        active_students=active_students,
        total_classes=total_classes,
        total_users=total_users,
        average_gpa=round(avg_gpa, 2),
        status_breakdown=status_breakdown,
        class_distribution=class_distribution,
        recent_students=[StudentOut.model_validate(s) for s in recent],
    )
