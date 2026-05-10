#!/usr/bin/env bash
set -euo pipefail

export DB_HOST="${DB_HOST:-127.0.0.1}"
export DB_PORT="${DB_PORT:-3306}"
export DB_USER="${DB_USER:-influencer_user}"
export DB_PASSWORD="${DB_PASSWORD:-influencer_password}"
export DB_NAME="${DB_NAME:-influencer_platform}"
export SECRET_KEY="${SECRET_KEY:-change-this-secret-in-production}"

mkdir -p /run/mysqld
chown -R mysql:mysql /run/mysqld /var/lib/mysql

echo "Starting MariaDB on 127.0.0.1:3306..."
mysqld_safe --datadir=/var/lib/mysql --bind-address=127.0.0.1 >/tmp/mariadb.log 2>&1 &
MYSQL_PID=$!

for _ in $(seq 1 60); do
  if mysqladmin ping -uroot --silent; then
    break
  fi
  sleep 1
done

if ! mysqladmin ping -uroot --silent; then
  echo "MariaDB failed to start"
  cat /tmp/mariadb.log
  exit 1
fi

SEEDED=$(mysql -uroot -Nse "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='${DB_NAME}' AND table_name='users';")
if [ "${SEEDED}" = "0" ]; then
  echo "Initializing database ${DB_NAME} from backend/init.sql..."
  mysql -uroot < backend/init.sql
else
  echo "Database ${DB_NAME} already initialized."
fi

mysql -uroot <<SQL
CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
CREATE USER IF NOT EXISTS '${DB_USER}'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'localhost';
GRANT ALL PRIVILEGES ON ${DB_NAME}.* TO '${DB_USER}'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

echo "Starting FastAPI on 0.0.0.0:8000..."
uvicorn app.main:app --app-dir /app/backend --host 0.0.0.0 --port 8000 &
API_PID=$!

echo "Starting Nginx on 0.0.0.0:3000..."
nginx -g "daemon off;" &
NGINX_PID=$!

echo "Application started successfully."
echo "Frontend: http://localhost:3000"
echo "Backend API docs: http://localhost:8000/docs"
echo "Health check: http://localhost:8000/health"

wait -n "${MYSQL_PID}" "${API_PID}" "${NGINX_PID}"
