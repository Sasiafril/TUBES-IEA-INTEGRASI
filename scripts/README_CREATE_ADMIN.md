# Cara Membuat Akun Admin

## Kredensial Default
- **Member ID**: `admin`
- **Password**: `admin123`
- **Role**: `ADMIN`

## Metode 1: Otomatis (Recommended)

Admin akan dibuat otomatis saat member-service pertama kali dijalankan jika environment variable `ADMIN_PASSWORD` di-set.

1. Pastikan environment variable di-set di `docker-compose.yml` atau `.env`:
```yaml
ADMIN_MEMBER_ID=admin
ADMIN_PASSWORD=admin123
```

2. Restart member-service:
```bash
docker-compose restart member-service
```

## Metode 2: Menggunakan Script Python

### Windows (PowerShell)
```powershell
.\scripts\create_admin.ps1
```

### Linux/macOS (Bash)
```bash
chmod +x scripts/create_admin.sh
./scripts/create_admin.sh
```

### Manual (dari host)
```bash
# Copy script ke container
docker cp scripts/create_admin.py member_service:/tmp/create_admin.py

# Jalankan script
docker exec member_service python /tmp/create_admin.py
```

## Metode 3: Via GraphQL Mutation

1. Buat member admin terlebih dahulu (jika belum ada):
```graphql
mutation {
  createMember(memberInput: {
    memberId: "admin"
    name: "Administrator"
    email: "admin@library.com"
    password: "admin123"
  }) {
    memberId
    name
    email
    role
  }
}
```

2. Update role menjadi admin:
```graphql
mutation {
  setMemberRole(id: 1, role: "admin") {
    memberId
    role
  }
}
```

Atau update langsung dengan password:
```graphql
mutation {
  updateMember(id: 1, memberInput: {
    role: "admin"
    password: "admin123"
  }) {
    memberId
    role
  }
}
```

## Metode 4: Langsung ke Database (Advanced)

```bash
# Masuk ke MySQL container
docker exec -it sasi_mysql mysql -uroot -prootpassword member_db

# Jalankan SQL
USE member_db;
INSERT INTO members (member_id, name, email, role, status, is_active, password_hash) 
VALUES ('admin', 'Administrator', 'admin@library.com', 'ADMIN', 'active', 1, NULL)
ON DUPLICATE KEY UPDATE role='ADMIN', status='active', is_active=1;
```

**Catatan**: Password harus di-set melalui aplikasi karena perlu di-hash. Gunakan metode 1, 2, atau 3 untuk set password.

## Verifikasi

Setelah membuat admin, verifikasi dengan login di frontend:
- Member ID: `admin`
- Password: `admin123`

Atau via GraphQL:
```graphql
mutation {
  signIn(memberId: "admin", password: "admin123") {
    memberId
    name
    role
  }
}
```

