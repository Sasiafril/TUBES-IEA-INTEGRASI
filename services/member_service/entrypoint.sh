#!/bin/sh
set -e

MYSQL_HOST=${MYSQL_HOST:-mysql}
MYSQL_USER=${MYSQL_USER:-root}
MYSQL_PASS=${MYSQL_PASSWORD:-rootpassword}

echo "Waiting for MySQL at $MYSQL_HOST..."

# Helper that prefers a plain connection and falls back to --ssl-mode=DISABLED for older clients
mysql_query() {
  # Try without ssl flags (may fail with TLS errors)
  if OUTPUT=$(mysql -h "$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" -N -e "$1" 2>/dev/null); then
    echo "$OUTPUT"
    return 0
  fi
  # Try older clients' flag
  if OUTPUT=$(mysql -h "$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" --ssl=0 -N -e "$1" 2>/dev/null); then
    echo "$OUTPUT"
    return 0
  fi
  # Try modern ssl-mode flag
  if OUTPUT=$(mysql -h "$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" --ssl-mode=DISABLED -N -e "$1" 2>/dev/null); then
    echo "$OUTPUT"
    return 0
  fi
  return 1
}

until mysql_query "SELECT 1" > /dev/null 2>&1; do
  sleep 1
done

echo "Checking for 'role' column in members table..."
ROLE_EXISTS=$(mysql_query "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='members' AND COLUMN_NAME='role';" 2>/dev/null || echo 0)

if [ "$ROLE_EXISTS" -eq "0" ]; then
  echo "Adding 'role' column..."
  mysql_query "ALTER TABLE members ADD COLUMN \`role\` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';" || echo "ALTER TABLE failed (might be safe to continue)"
fi

# Check for password_hash column
PASS_EXISTS=$(mysql_query "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='members' AND COLUMN_NAME='password_hash';" 2>/dev/null || echo 0)
if [ "$PASS_EXISTS" -eq "0" ]; then
  echo "Adding 'password_hash' column..."
  mysql_query "ALTER TABLE members ADD COLUMN \`password_hash\` VARCHAR(255) DEFAULT NULL;" || echo "ALTER TABLE for password_hash failed (might be safe to continue)"
fi

# Normalize existing role values
echo "Normalizing role values to uppercase..."
mysql -h "$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" --ssl-mode=DISABLED -e "UPDATE members SET role = UPPER(role) WHERE role IS NOT NULL;" || true

# Run alembic migrations (best-effort)
echo "Running alembic migrations..."
alembic -c alembic.ini upgrade head || echo "Alembic upgrade failed (non-fatal)"

# Start the app
exec uvicorn main:app --host 0.0.0.0 --port 8002
