import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SEED_DEMO_DATA"] = "true"

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.seed import seed_initial_data


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        seed_initial_data(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def login_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_auth_flow(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    # Login as seeded admin
    headers = login_headers(client, "admin", "admin123")
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "admin"

    # Register a new user
    reg = client.post(
        "/api/auth/register",
        json={
            "username": "newstaff",
            "email": "newstaff@studenthub.edu",
            "full_name": "New Staff Member",
            "password": "password123",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["user"]["role"] == "staff"


def test_users_rbac_and_crud(client: TestClient):
    admin_headers = login_headers(client, "admin", "admin123")
    staff_headers = login_headers(client, "staff", "staff123")

    # Staff can view users but cannot create users
    res_list = client.get("/api/users", headers=staff_headers)
    assert res_list.status_code == 200
    assert len(res_list.json()) >= 2

    res_forbidden = client.post(
        "/api/users",
        headers=staff_headers,
        json={
            "username": "blocked",
            "email": "blocked@example.com",
            "full_name": "Blocked User",
            "password": "password123",
            "role": "staff",
        },
    )
    assert res_forbidden.status_code == 403

    # Admin can create, update, and delete user
    created = client.post(
        "/api/users",
        headers=admin_headers,
        json={
            "username": "advisor1",
            "email": "advisor1@studenthub.edu",
            "full_name": "Advisor One",
            "password": "password123",
            "role": "staff",
        },
    )
    assert created.status_code == 201
    uid = created.json()["id"]

    updated = client.put(
        f"/api/users/{uid}",
        headers=admin_headers,
        json={"role": "admin", "full_name": "Senior Advisor"},
    )
    assert updated.status_code == 200
    assert updated.json()["role"] == "admin"
    assert updated.json()["full_name"] == "Senior Advisor"

    deleted = client.delete(f"/api/users/{uid}", headers=admin_headers)
    assert deleted.status_code == 204


def test_classes_students_and_dashboard(client: TestClient):
    headers = login_headers(client, "admin", "admin123")

    # Create a class
    cls_res = client.post(
        "/api/classes",
        headers=headers,
        json={
            "code": "AI-2026C",
            "name": "Artificial Intelligence K26-C",
            "department": "AI",
            "advisor_name": "Dr. Pham Van Duc",
            "academic_year": "2025-2026",
            "capacity": 30,
        },
    )
    assert cls_res.status_code == 201
    class_id = cls_res.json()["id"]

    # Create a student in that class
    stu_res = client.post(
        "/api/students",
        headers=headers,
        json={
            "student_code": "SV2026999",
            "full_name": "Bui Minh Khoi",
            "email": "khoi.bui@university.edu",
            "phone": "0912345678",
            "date_of_birth": "2005-08-15",
            "gender": "male",
            "gpa": 3.85,
            "status": "active",
            "notes": "Top performer",
            "class_id": class_id,
        },
    )
    assert stu_res.status_code == 201
    student_id = stu_res.json()["id"]
    assert stu_res.json()["classroom"]["code"] == "AI-2026C"

    # Search & filter students
    search_res = client.get(
        f"/api/students?search=Khoi&class_id={class_id}&status=active",
        headers=headers,
    )
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1
    assert search_res.json()["items"][0]["student_code"] == "SV2026999"

    # Update student
    upd_res = client.put(
        f"/api/students/{student_id}",
        headers=headers,
        json={"gpa": 3.95, "status": "graduated"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["gpa"] == 3.95
    assert upd_res.json()["status"] == "graduated"

    # Dashboard stats reflect new data
    stats_res = client.get("/api/dashboard/stats", headers=headers)
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_students"] == 7
    assert stats["total_classes"] == 4
    assert stats["status_breakdown"]["graduated"] >= 2

    # Delete student & class
    assert client.delete(f"/api/students/{student_id}", headers=headers).status_code == 204
    assert client.delete(f"/api/classes/{class_id}", headers=headers).status_code == 204
