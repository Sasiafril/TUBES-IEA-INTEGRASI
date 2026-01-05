# manual_admin_seed.ps1
# Windows PowerShell helper to add `role` column and seed/promote an admin in the local MySQL container.
# Usage: Open PowerShell in repo root and run: .\scripts\manual_admin_seed.ps1

$mysqlContainer = "sasi_mysql"
$rootUser = "root"
$rootPass = "rootpassword"

# SQL commands to run (idempotent-ish)
# Note: Now using member_db (Database per Service pattern)
$sqls = @(
    "USE member_db;",
    "SET SESSION sql_mode='';", # allow enum modification without strict checks
    # Add role column if missing
    "ALTER TABLE members ADD COLUMN IF NOT EXISTS \`role\` ENUM('admin','member') NOT NULL DEFAULT 'member';",
    # Normalize values to uppercase for compatibility with SQLAlchemy enums (ADMIN/MEMBER)
    "UPDATE members SET role = UPPER(role) WHERE role IS NOT NULL;",
    # Convert enum to uppercase set (safe for MySQL 8+)
    "ALTER TABLE members MODIFY COLUMN \`role\` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';"
)

foreach ($cmd in $sqls) {
    Write-Host "Running on $mysqlContainer: $cmd" -ForegroundColor Cyan
    docker exec -i $mysqlContainer mysql -u$rootUser -p$rootPass -e "$cmd"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Command failed: $cmd" -ForegroundColor Red
    }
}

Write-Host "Manual admin seed helper finished. To seed admin account data, set env vars and restart member service or run the GraphQL create_member mutation." -ForegroundColor Green

# Example GraphQL create (optional):
# Invoke-RestMethod -Uri http://localhost:8002/graphql -Method POST -ContentType 'application/json' -Body '{"query":"mutation { createMember(memberInput:{memberId:\"ADMIN\",name:\"Administrator\",email:\"admin@example.com\"}) { memberId email role } }" }' | ConvertTo-Json -Depth 5
