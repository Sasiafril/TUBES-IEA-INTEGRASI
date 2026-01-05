# Quick Fix Admin Account

## Masalah
Error: `Access denied for user 'library_user'@'%' to database 'member_db'`

## Solusi Cepat

### 1. Fix Database & Privileges
```powershell
# Jalankan script fix databases
.\scripts\fix-databases.ps1
```

Atau manual:
```powershell
# Create databases
docker exec sasi_mysql mysql -uroot -prootpassword -e "CREATE DATABASE IF NOT EXISTS book_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; CREATE DATABASE IF NOT EXISTS member_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; CREATE DATABASE IF NOT EXISTS borrowing_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; CREATE DATABASE IF NOT EXISTS return_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Grant privileges
docker exec sasi_mysql mysql -uroot -prootpassword -e "GRANT ALL PRIVILEGES ON book_db.* TO 'library_user'@'%'; GRANT ALL PRIVILEGES ON member_db.* TO 'library_user'@'%'; GRANT ALL PRIVILEGES ON borrowing_db.* TO 'library_user'@'%'; GRANT ALL PRIVILEGES ON return_db.* TO 'library_user'@'%'; FLUSH PRIVILEGES;"

# Restart member-service
docker restart member_service
```

### 2. Fix Admin Account
```powershell
# Copy dan jalankan script fix admin
docker cp "C:\Users\Muham\OneDrive\Kuliah\Semester 5\EAI\sasi\scripts\fix_admin.py" member_service:/tmp/fix_admin.py
docker exec member_service python /tmp/fix_admin.py
```

## Kredensial Admin
- **Member ID**: `admin`
- **Password**: `admin123`
- **Role**: `ADMIN`

## Verifikasi
Setelah fix, coba login di frontend dengan kredensial di atas.

