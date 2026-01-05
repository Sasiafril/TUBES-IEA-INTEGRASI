Manual admin seed helper

Purpose
- Provides an easy way to add/repair the `role` column and normalize enum values in the local MySQL container, then optionally create/promote an admin via GraphQL.

Usage (PowerShell on Windows)
1. From project root (where docker-compose.yml lives):
   .\scripts\manual_admin_seed.ps1

What it runs
- Adds `role` column if missing: ALTER TABLE ... ADD COLUMN IF NOT EXISTS `role` ENUM('admin','member') NOT NULL DEFAULT 'member';
- Normalizes values to uppercase: UPDATE library_db.members SET role = UPPER(role);
- Changes enum allowed values to uppercase: ALTER TABLE ... MODIFY COLUMN `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';

Follow-up
- After running the script, restart the member service container:
  docker restart member_service
- Verify admin exists (replace ADMIN memberId if you set a different env var):
  Invoke-RestMethod -Uri http://localhost:8000/graphql -Method POST -ContentType 'application/json' -Body '{"query":"query { member(memberId:\"ADMIN\"){ memberId name email role } }"}' | ConvertTo-Json -Depth 5

Bash (Linux / macOS) usage
- Run the cross-platform SQL directly from the repo root:
  chmod +x scripts/manual_admin_seed.sh
  MYSQL_CONTAINER=sasi_mysql MYSQL_USER=root MYSQL_PASS=rootpassword ./scripts/manual_admin_seed.sh

Manual SQL file
- You can also run the SQL directly:
  docker exec -i sasi_mysql mysql -uroot -prootpassword < scripts/manual_admin_seed.sql

Git commit suggestion
- git add services/member_service/database.py scripts/manual_admin_seed.ps1 scripts/manual_admin_seed.sh scripts/manual_admin_seed.sql scripts/README_MANUAL_SEED.md env.example
- git commit -m "chore(dev): add manual admin seed helpers (powershell/bash/sql) and env.example admin vars"
- git push
