# PowerShell script untuk memperbaiki database dan privileges
# Usage: .\scripts\fix-databases.ps1

Write-Host "Creating databases and granting privileges..." -ForegroundColor Cyan

$mysqlContainer = "sasi_mysql"
$rootUser = "root"
$rootPass = "rootpassword"

# Create databases
$createDbs = @(
    "CREATE DATABASE IF NOT EXISTS book_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
    "CREATE DATABASE IF NOT EXISTS member_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
    "CREATE DATABASE IF NOT EXISTS borrowing_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
    "CREATE DATABASE IF NOT EXISTS return_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
)

foreach ($sql in $createDbs) {
    Write-Host "Executing: $sql" -ForegroundColor Yellow
    docker exec $mysqlContainer mysql -u$rootUser -p$rootPass -e $sql
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to create database" -ForegroundColor Red
    }
}

# Grant privileges
$grantPrivs = @(
    "GRANT ALL PRIVILEGES ON book_db.* TO 'library_user'@'%';",
    "GRANT ALL PRIVILEGES ON member_db.* TO 'library_user'@'%';",
    "GRANT ALL PRIVILEGES ON borrowing_db.* TO 'library_user'@'%';",
    "GRANT ALL PRIVILEGES ON return_db.* TO 'library_user'@'%';",
    "FLUSH PRIVILEGES;"
)

foreach ($sql in $grantPrivs) {
    Write-Host "Executing: $sql" -ForegroundColor Yellow
    docker exec $mysqlContainer mysql -u$rootUser -p$rootPass -e $sql
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to grant privileges" -ForegroundColor Red
    }
}

Write-Host "`nVerifying databases..." -ForegroundColor Cyan
docker exec $mysqlContainer mysql -u$rootUser -p$rootPass -e "SHOW DATABASES;"

Write-Host "`nVerifying privileges..." -ForegroundColor Cyan
docker exec $mysqlContainer mysql -u$rootUser -p$rootPass -e "SHOW GRANTS FOR 'library_user'@'%';"

Write-Host "`n✓ Databases created and privileges granted!" -ForegroundColor Green
Write-Host "Restarting member-service..." -ForegroundColor Yellow
docker restart member_service

Write-Host "`n✓ Done! Please wait a few seconds for member-service to restart." -ForegroundColor Green

