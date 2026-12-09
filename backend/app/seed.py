from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Classroom, Student, StudentStatus, User, UserRole
from app.security import hash_password


def seed_initial_data(db: Session) -> None:
    """Populate initial demo users, classes, and students if the database is empty."""
    existing_user = db.scalar(select(User.id).limit(1))
    if existing_user is not None:
        return

    admin = User(
        username="admin",
        email="admin@studenthub.edu",
        full_name="System Administrator",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    staff = User(
        username="staff",
        email="staff@studenthub.edu",
        full_name="Academic Staff",
        password_hash=hash_password("staff123"),
        role=UserRole.STAFF.value,
        is_active=True,
    )
    db.add_all([admin, staff])
    db.flush()

    classes = [
        Classroom(
            code="CS-2026A",
            name="Computer Science K26-A",
            department="Computer Science",
            advisor_name="Dr. Nguyen Minh Tuan",
            academic_year="2025-2026",
            capacity=40,
        ),
        Classroom(
            code="DS-2026B",
            name="Data Science & AI K26-B",
            department="Data Science",
            advisor_name="Assoc. Prof. Tran Lan Anh",
            academic_year="2025-2026",
            capacity=35,
        ),
        Classroom(
            code="SE-2025A",
            name="Software Engineering K25-A",
            department="Software Engineering",
            advisor_name="MSc. Le Hoang Nam",
            academic_year="2025-2026",
            capacity=45,
        ),
    ]
    db.add_all(classes)
    db.flush()

    students = [
        Student(
            student_code="SV2026001",
            full_name="Nguyen Van An",
            email="an.nguyen@university.edu",
            phone="0901234501",
            date_of_birth=date(2005, 3, 14),
            gender="male",
            gpa=3.72,
            status=StudentStatus.ACTIVE.value,
            notes="Dean's list candidate",
            class_id=classes[0].id,
            created_by=admin.id,
        ),
        Student(
            student_code="SV2026002",
            full_name="Tran Thi Bich Ngoc",
            email="ngoc.tran@university.edu",
            phone="0901234502",
            date_of_birth=date(2005, 7, 22),
            gender="female",
            gpa=3.88,
            status=StudentStatus.ACTIVE.value,
            notes="AI research club lead",
            class_id=classes[1].id,
            created_by=admin.id,
        ),
        Student(
            student_code="SV2026003",
            full_name="Le Quang Huy",
            email="huy.le@university.edu",
            phone="0901234503",
            date_of_birth=date(2004, 11, 5),
            gender="male",
            gpa=3.25,
            status=StudentStatus.ACTIVE.value,
            notes="Backend internship track",
            class_id=classes[2].id,
            created_by=staff.id,
        ),
        Student(
            student_code="SV2026004",
            full_name="Pham Minh Chau",
            email="chau.pham@university.edu",
            phone="0901234504",
            date_of_birth=date(2005, 1, 19),
            gender="female",
            gpa=3.54,
            status=StudentStatus.ON_LEAVE.value,
            notes="Exchange semester approved",
            class_id=classes[0].id,
            created_by=staff.id,
        ),
        Student(
            student_code="SV2025005",
            full_name="Vo Duc Khanh",
            email="khanh.vo@university.edu",
            phone="0901234505",
            date_of_birth=date(2003, 9, 30),
            gender="male",
            gpa=3.61,
            status=StudentStatus.GRADUATED.value,
            notes="Graduated with honors",
            class_id=classes[2].id,
            created_by=admin.id,
        ),
        Student(
            student_code="SV2026006",
            full_name="Do Hai Yen",
            email="yen.do@university.edu",
            phone="0901234506",
            date_of_birth=date(2005, 5, 10),
            gender="female",
            gpa=3.91,
            status=StudentStatus.ACTIVE.value,
            notes="Scholarship recipient",
            class_id=classes[1].id,
            created_by=admin.id,
        ),
    ]
    db.add_all(students)
    db.commit()
