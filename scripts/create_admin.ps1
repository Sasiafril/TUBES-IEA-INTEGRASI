# PowerShell script untuk membuat akun admin
# Usage: .\scripts\create_admin.ps1

Write-Host "Creating admin account..." -ForegroundColor Cyan

# Copy script ke container dan jalankan
docker cp scripts/create_admin.py member_service:/tmp/create_admin.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to copy script to container" -ForegroundColor Red
    exit 1
}

docker exec member_service python /tmp/create_admin.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Admin account created successfully!" -ForegroundColor Green
    Write-Host "  - Member ID: admin" -ForegroundColor Yellow
    Write-Host "  - Password: admin123" -ForegroundColor Yellow
} else {
    Write-Host "✗ Failed to create admin account" -ForegroundColor Red
    exit 1
}

