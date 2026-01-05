#!/usr/bin/env bash
set -euo pipefail

# Bash helper to run the cross-platform SQL on the MySQL container
# Usage from repo root:
#   chmod +x scripts/manual_admin_seed.sh
#   MYSQL_CONTAINER=sasi_mysql MYSQL_USER=root MYSQL_PASS=rootpassword ./scripts/manual_admin_seed.sh

MYSQL_CONTAINER=${MYSQL_CONTAINER:-sasi_mysql}
MYSQL_USER=${MYSQL_USER:-root}
MYSQL_PASS=${MYSQL_PASS:-rootpassword}
SQL_FILE="scripts/manual_admin_seed.sql"

if [ ! -f "$SQL_FILE" ]; then
  echo "SQL file not found: $SQL_FILE"
  exit 1
fi

echo "Running $SQL_FILE against container $MYSQL_CONTAINER"
docker exec -i "$MYSQL_CONTAINER" mysql -u"$MYSQL_USER" -p"$MYSQL_PASS" < "$SQL_FILE"

echo "SQL applied. Restart the member service to let it pick up changes: docker restart member_service"

echo "To seed/promote admin account, set env vars (ADMIN_*) and either restart the member service or call the GraphQL create/update mutations."