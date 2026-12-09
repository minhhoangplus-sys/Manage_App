#!/usr/bin/env bash
set -euo pipefail

# Native Ubuntu deployment script for StudentHub (PostgreSQL + FastAPI + Next.js + Nginx + systemd)
# Run from the repository root inside Ubuntu:
#   chmod +x deploy/ubuntu-native-setup.sh
#   ./deploy/ubuntu-native-setup.sh

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_USER="${SUDO_USER:-$USER}"
DB_NAME="${POSTGRES_DB:-student_db}"
DB_USER="${POSTGRES_USER:-student_admin}"
DB_PASS="${POSTGRES_PASSWORD:-student_pass}"

echo "==> Installing system dependencies (PostgreSQL, Python, Node.js 22, Nginx)..."
sudo apt-get update -y
sudo apt-get install -y curl ca-certificates gnupg python3 python3-venv python3-pip postgresql postgresql-contrib nginx

if ! command -v node >/dev/null 2>&1 || [ "$(node -v | sed 's/v//' | cut -d. -f1)" -lt 20 ]; then
  curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi

echo "==> Configuring PostgreSQL database and user..."
sudo systemctl enable --now postgresql
sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname='${DB_USER}'" | grep -q 1 || \
  sudo -u postgres psql -c "CREATE USER ${DB_USER} WITH PASSWORD '${DB_PASS}';"
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='${DB_NAME}'" | grep -q 1 || \
  sudo -u postgres psql -c "CREATE DATABASE ${DB_NAME} OWNER ${DB_USER};"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};"

echo "==> Setting up Python FastAPI backend..."
cd "${APP_DIR}/backend"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [ ! -f .env ]; then
  JWT_SECRET="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
  cat > .env <<EOF
DATABASE_URL=postgresql://${DB_USER}:${DB_PASS}@localhost:5432/${DB_NAME}
JWT_SECRET_KEY=${JWT_SECRET}
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=720
CORS_ORIGINS=http://localhost,http://127.0.0.1,http://localhost:3000
SEED_DEMO_DATA=true
EOF
fi

echo "==> Building Next.js frontend..."
cd "${APP_DIR}/frontend"
npm install --no-audit --no-fund
BACKEND_INTERNAL_URL="http://127.0.0.1:8000" NEXT_PUBLIC_API_URL="" npm run build

echo "==> Installing systemd services..."
sed -e "s|__APP_USER__|${APP_USER}|g" -e "s|__APP_DIR__|${APP_DIR}|g" \
  "${APP_DIR}/deploy/systemd/student-backend.service" | sudo tee /etc/systemd/system/student-backend.service >/dev/null
sed -e "s|__APP_USER__|${APP_USER}|g" -e "s|__APP_DIR__|${APP_DIR}|g" \
  "${APP_DIR}/deploy/systemd/student-frontend.service" | sudo tee /etc/systemd/system/student-frontend.service >/dev/null

sudo systemctl daemon-reload
sudo systemctl enable --now student-backend student-frontend

echo "==> Configuring Nginx reverse proxy..."
sudo cp "${APP_DIR}/deploy/nginx/student-manager.conf" /etc/nginx/sites-available/student-manager
sudo ln -sf /etc/nginx/sites-available/student-manager /etc/nginx/sites-enabled/student-manager
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx

IP_ADDR="$(hostname -I | awk '{print $1}')"
echo ""
echo "============================================================"
echo " StudentHub deployed successfully!"
echo " Web App:     http://${IP_ADDR}/"
echo " API Docs:    http://${IP_ADDR}/docs"
echo " Demo Admin:  admin / admin123"
echo " Demo Staff:  staff / staff123"
echo "============================================================"
echo "Check service status:"
echo "  sudo systemctl status postgresql student-backend student-frontend nginx"
