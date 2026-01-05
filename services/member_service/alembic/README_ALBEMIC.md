Alembic migration notes for member_service

Purpose
- Provide a formal migration to add/normalize the `role` column in the `members` table for production-safe deployments.

How to use
1. Ensure alembic is installed in the service environment (add to requirements.txt if not present):
   pip install alembic
2. From `services/member_service` folder, initialize or use the provided migration files:
   ALEMBIC_CONFIG environment variable is optional; run:
   alembic -c alembic.ini upgrade head

Notes
- The migration uses raw SQL for MySQL compatibility. It is idempotent and safe for upgrade.
- Downgrade will DROP the column; be careful on production databases (backup data first).