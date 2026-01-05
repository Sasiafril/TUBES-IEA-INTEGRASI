Git commit & push instructions (run locally)

Files to add:
- services/member_service/database.py (contains the seeder and safe-check logic)
- scripts/manual_admin_seed.ps1
- scripts/README_MANUAL_SEED.md
- env.example (added admin env vars)

Recommended steps (from repo root):

1) Ensure your repo is initialized and up-to-date:
   git status
   git checkout -b feature/admin-seeder

2) Stage changes and commit:
   git add services/member_service/database.py scripts/manual_admin_seed.ps1 scripts/README_MANUAL_SEED.md env.example
   git commit -m "chore(dev): add manual admin seeder helper and env.example admin vars"

3) Push branch to remote and open a PR:
   git push -u origin HEAD

4) After merging deploy/restart backend:
   docker-compose up --build -d
   docker restart member_service

5) (Optional) Run the PowerShell helper to ensure DB enum is normalized (Windows):
   .\scripts\manual_admin_seed.ps1

Notes:
- If your CI/CD or production setup requires migrations, create an Alembic migration for the role column rather than relying on this helper in production.
- If the workspace on your machine is not a git repo, run `git init` and connect to the remote first or run the commands from the correct project root.
