# StudentHub — Full-Stack Student Management System

A full-stack student management application built with **PostgreSQL**, **Python FastAPI**, and **React + Next.js**, designed for self-hosting on an **Ubuntu Linux VirtualBox VM**.

## Features
- **Authentication & Multi-User RBAC:** JWT login, registration, and role-based access (`admin` and `staff`).
- **User Management (`/users`):** Directory of system accounts; Admins can create users, change roles, toggle active status, reset passwords, and delete accounts.
- **Class Management (`/classes`):** Create/edit/delete classes with department, advisor, academic year, and live enrollment vs. capacity tracking.
- **Student Management (`/students`):** Full CRUD, live search (by code, name, email, phone), filter by class and status (`active`, `on_leave`, `graduated`, `suspended`), GPA tracking, and pagination.
- **Dashboard (`/dashboard`):** Live KPI summary cards, student status breakdown, class capacity bars, and recently added students.

### Default Demo Accounts (Auto-Seeded on First Run)
| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` |
| **Staff** | `staff` | `staff123` |

---

## Project Structure
```text
├── backend/                     # Python FastAPI + SQLAlchemy 2.0 + PostgreSQL
│   ├── app/
│   │   ├── main.py              # FastAPI entrypoint, CORS, auto table init & seed
│   │   ├── models.py            # User, Classroom, Student tables
│   │   ├── schemas.py           # Pydantic v2 request/response schemas
│   │   ├── security.py          # bcrypt password hashing + PyJWT auth
│   │   └── routers/             # auth, users, classes, students, dashboard
│   ├── tests/test_api.py        # Automated pytest API suite
│   └── Dockerfile
├── frontend/                    # React + Next.js 15 + TypeScript + Tailwind CSS
│   ├── src/app/                 # Login, Register, Dashboard, Students, Classes, Users
│   └── Dockerfile
├── deploy/
│   ├── nginx/                   # Reverse proxy configs (Docker & native Ubuntu)
│   ├── systemd/                 # systemd unit templates for native Ubuntu
│   └── ubuntu-native-setup.sh   # One-command native Ubuntu installer
└── docker-compose.yml           # Postgres + FastAPI + Next.js + Nginx stack
```

---

## Deploying to a VirtualBox Ubuntu VM

### Step 0: VirtualBox Network Setup (So Windows Browser Can Reach the VM)
In VirtualBox → VM **Settings → Network**:
- **Option 1 (Easiest — Bridged Adapter):** Set *Attached to* = **Bridged Adapter**. Inside Ubuntu, run `hostname -I` to get the VM's LAN IP (e.g. `192.168.1.50`), then open `http://192.168.1.50` in your Windows browser.
- **Option 2 (NAT + Port Forwarding):** Keep *NAT*, open **Advanced → Port Forwarding**, and add:
  - Host Port `8080` → Guest Port `80` (TCP)
  - Then open `http://localhost:8080` in your Windows browser.

Copy or `git clone` this repository onto your Ubuntu VM, then choose **Option A** (Docker) or **Option B** (Native).

---

### Option A: Deploy with Docker Compose (Recommended / Fastest)

1. Install Docker & Docker Compose plugin on Ubuntu:
   ```bash
   sudo apt-get update
   sudo apt-get install -y docker.io docker-compose-v2
   sudo usermod -aG docker $USER
   newgrp docker
   ```
2. Configure environment variables (optional):
   ```bash
   cp .env.example .env
   ```
3. Build and start all services (`postgres`, `backend`, `frontend`, `nginx`):
   ```bash
   docker compose up -d --build
   ```
4. Verify containers are running:
   ```bash
   docker compose ps
   ```
5. Open the app:
   - Web App: `http://<VM_IP>/` (or `http://localhost:8080/` with NAT port forwarding)
   - FastAPI Swagger Docs: `http://<VM_IP>/docs`

---

### Option B: Deploy Natively on Ubuntu (PostgreSQL + systemd + Nginx)

Run the automated setup script from the repository root inside Ubuntu:
```bash
chmod +x deploy/ubuntu-native-setup.sh
./deploy/ubuntu-native-setup.sh
```

The script installs PostgreSQL, Python venv + FastAPI, Node.js 22 + Next.js production build, registers `student-backend` and `student-frontend` systemd services, and configures Nginx on port `80`.

Verify all services are active:
```bash
sudo systemctl status postgresql student-backend student-frontend nginx --no-pager
```

---

## Local Development & Verification

### Backend Tests
```bash
cd backend
python -m venv .venv
# Windows: .\.venv\Scripts\pip.exe install -r requirements.txt
# Linux:   .venv/bin/pip install -r requirements.txt
# Run tests:
python -m pytest -v
```

### Frontend Build
```bash
cd frontend
npm install
npm run build
```

---

## Suggested Screenshots for Exercise 2 Report
1. Ubuntu VM terminal showing `docker compose ps` (or `systemctl status postgresql student-backend student-frontend nginx`).
2. PostgreSQL table verification (`psql` listing `users`, `classes`, `students`).
3. FastAPI interactive docs (`http://<VM_IP>/docs`).
4. Live Next.js app in browser: Login, Dashboard stats, Students search/CRUD modal, Classes capacity cards, and Users & Roles page.
