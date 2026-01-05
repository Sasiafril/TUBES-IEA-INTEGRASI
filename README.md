# Sistem Peminjaman Buku - Microservices Architecture

Sistem peminjaman buku berbasis microservices menggunakan Python, FastAPI, GraphQL, dan MySQL. Sistem ini terdiri dari 4 microservices utama yang terintegrasi melalui GraphQL Gateway.

## 📋 Daftar Isi

- [Arsitektur Sistem](#arsitektur-sistem)
- [Teknologi yang Digunakan](#teknologi-yang-digunakan)
- [Struktur Proyek](#struktur-proyek)
- [Persyaratan](#persyaratan)
- [Instalasi dan Setup](#instalasi-dan-setup)
- [Menjalankan Aplikasi](#menjalankan-aplikasi)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## 🏗️ Arsitektur Sistem

Sistem ini mengimplementasikan arsitektur microservices dengan 4 service utama menggunakan **Database per Service** pattern (setiap service memiliki database sendiri):

### 1. **Book Service** (Port 8001)
- Mengelola informasi dan koleksi buku
- Menyediakan informasi ketersediaan buku
- CRUD operations untuk buku

### 2. **Member Service** (Port 8002)
- Mengelola data anggota perpustakaan
- Menyediakan validasi anggota
- Pendaftaran dan pengelolaan anggota

### 3. **Borrowing Service** (Port 8003) ⭐
- Mengelola proses peminjaman buku
- Menentukan jatuh tempo peminjaman
- Terintegrasi dengan Book Service dan Member Service

### 4. **Return Service** (Port 8004)
- Mengelola proses pengembalian buku
- Mendeteksi keterlambatan pengembalian
- Terintegrasi dengan Borrowing Service

### 5. **GraphQL Gateway** (Port 8000)
- Gateway utama untuk mengakses semua services
- Mengintegrasikan semua service melalui GraphQL
- Single endpoint untuk semua operasi

### Database per Service Pattern

Setiap microservice memiliki database sendiri untuk isolasi data dan independensi:

- **Book Service** → `book_db`
- **Member Service** → `member_db`
- **Borrowing Service** → `borrowing_db`
- **Return Service** → `return_db`

**Keuntungan:**
- ✅ Isolasi data antar service
- ✅ Independent scaling per service
- ✅ Independent deployment
- ✅ Mencegah data leakage antar service

## 🛠️ Teknologi yang Digunakan

- **Python 3.11+**
- **FastAPI** - Web framework untuk API
- **Strawberry GraphQL** - GraphQL implementation
- **SQLAlchemy** - ORM untuk database
- **MySQL 8.0** - Database
- **Docker & Docker Compose** - Containerization
- **aiomysql** - Async MySQL driver

## 📁 Struktur Proyek

```
sasi/
├── services/
│   ├── book_service/
│   │   ├── main.py          # FastAPI application
│   │   ├── database.py      # Database configuration
│   │   ├── models.py        # SQLAlchemy models
│   │   ├── schema.py        # GraphQL schema
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   ├── member_service/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schema.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   ├── borrowing_service/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schema.py
│   │   ├── service_client.py  # HTTP client untuk komunikasi antar service
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── return_service/
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schema.py
│       ├── service_client.py
│       ├── requirements.txt
│       └── Dockerfile
├── gateway/
│   ├── main.py              # GraphQL Gateway
│   ├── schema.py            # Unified GraphQL schema
│   ├── service_client.py    # HTTP client untuk semua services
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml       # Docker Compose configuration
├── requirements.txt         # Root dependencies
├── .env.example            # Environment variables template
└── README.md               # Dokumentasi ini
```

## 📦 Persyaratan

- Python 3.11 atau lebih tinggi
- Docker dan Docker Compose
- MySQL 8.0 (atau menggunakan Docker)
- Git

## 🚀 Instalasi dan Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd sasi
```

### 2. Setup Environment Variables

Copy file `env.example` menjadi `.env` dan sesuaikan konfigurasi:

```bash
# Windows PowerShell
Copy-Item env.example .env

# Linux/Mac
cp env.example .env
```

Edit file `.env` sesuai kebutuhan Anda (opsional, default sudah bisa digunakan).

### 3. Menjalankan dengan Docker Compose (Recommended)

```bash
docker-compose up --build
```

Ini akan:
- Membuat dan menjalankan MySQL container (port 4000)
- Membuat dan menjalankan semua microservices
- Membuat dan menjalankan GraphQL Gateway (port 8000)

**Tunggu sampai semua service status "Up"** (biasanya 1-2 menit).

> Catatan: Role management (admin/member) kini ditambahkan di `Member Service`. Setelah menarik perubahan kode, jalankan kembali backend dengan `docker-compose up --build` agar service dan (jika perlu) skema database ter-update. Jika tabel `members` sudah ada, Anda mungkin perlu menjalankan migrasi manual atau menambahkan kolom `role` pada tabel `members` di database (atau drop & recreate pada pengembangan lokal).

### 4. Menjalankan Frontend

Setelah backend berjalan, jalankan frontend dengan HTTP server:

**Opsi A: Python HTTP Server**
```bash
cd frontend
python -m http.server 8080
```

**Opsi B: Node.js HTTP Server**
```bash
cd frontend
npx http-server -p 8080
```

**Opsi C: VS Code Live Server**
- Install extension "Live Server"
- Klik kanan pada `frontend/index.html`
- Pilih "Open with Live Server"

Kemudian buka browser: `http://localhost:8080`

### 5. Menjalankan Secara Manual (Development)

#### Setup Database

Pastikan MySQL sudah berjalan dan buat database terpisah untuk setiap service (Database per Service pattern):

```sql
-- Create separate databases for each microservice
CREATE DATABASE book_db;
CREATE DATABASE member_db;
CREATE DATABASE borrowing_db;
CREATE DATABASE return_db;

-- Create user and grant privileges
CREATE USER 'library_user'@'localhost' IDENTIFIED BY 'library_password';
GRANT ALL PRIVILEGES ON book_db.* TO 'library_user'@'localhost';
GRANT ALL PRIVILEGES ON member_db.* TO 'library_user'@'localhost';
GRANT ALL PRIVILEGES ON borrowing_db.* TO 'library_user'@'localhost';
GRANT ALL PRIVILEGES ON return_db.* TO 'library_user'@'localhost';
FLUSH PRIVILEGES;
```

**Catatan:** Jika menggunakan Docker Compose, database akan dibuat otomatis melalui script `scripts/init-databases.sql`.

#### Install Dependencies

Untuk setiap service:

```bash
# Book Service
cd services/book_service
pip install -r requirements.txt

# Member Service
cd ../member_service
pip install -r requirements.txt

# Borrowing Service
cd ../borrowing_service
pip install -r requirements.txt

# Return Service
cd ../return_service
pip install -r requirements.txt

# Gateway
cd ../../gateway
pip install -r requirements.txt
```

#### Menjalankan Services

Buka terminal terpisah untuk setiap service:

```bash
# Terminal 1 - Book Service
cd services/book_service
uvicorn main:app --host 0.0.0.0 --port 8001

# Terminal 2 - Member Service
cd services/member_service
uvicorn main:app --host 0.0.0.0 --port 8002

# Terminal 3 - Borrowing Service
cd services/borrowing_service
uvicorn main:app --host 0.0.0.0 --port 8003

# Terminal 4 - Return Service
cd services/return_service
uvicorn main:app --host 0.0.0.0 --port 8004

# Terminal 5 - Gateway
cd gateway
uvicorn main:app --host 0.0.0.0 --port 8000
```

## 🎨 Frontend Features

### Dashboard
- **Card Layout**: Daftar semua buku dalam grid card yang modern
- **Cover Image**: Setiap buku menampilkan cover (placeholder atau image URL)
- **Tombol Aksi**: Setiap card memiliki tombol PINJAM dan KEMBALIKAN
- **Search & Filter**: 
  - Cari berdasarkan judul, penulis, atau ISBN
  - Filter: Semua Buku, Tersedia, Tidak Tersedia, Buku yang Saya Pinjam
- **Pagination**: Navigasi halaman untuk daftar buku yang banyak
- **Denda Display**: Menampilkan denda langsung di card untuk buku yang terlambat

### Authentication
- **Sign Up**: Daftar anggota baru
- **Sign In**: Masuk dengan ID Anggota
- **User Session**: Session tersimpan di localStorage
- **User Info**: Menampilkan nama dan ID anggota di header

### Modal Dialog
- **Modal Pinjam**: Input ID Anggota untuk pinjam buku
- **Modal Kembalikan**: Konfirmasi pengembalian dengan info denda (jika terlambat)

## 📚 API Documentation

### GraphQL Gateway Endpoint

**URL:** `http://localhost:8000/graphql`

Gunakan GraphQL Playground atau tool GraphQL lainnya untuk mengakses endpoint ini.

**Frontend:** `http://localhost:8080` (setelah menjalankan HTTP server)

### Service Endpoints

- **Book Service:** `http://localhost:8001/graphql`
- **Member Service:** `http://localhost:8002/graphql`
- **Borrowing Service:** `http://localhost:8003/graphql`
- **Return Service:** `http://localhost:8004/graphql`

### Contoh Query GraphQL

#### 1. Query Semua Buku

```graphql
query {
  books {
    id
    isbn
    title
    author
    availableCopies
  }
}
```

#### 2. Query Buku Berdasarkan ID

```graphql
query {
  book(id: 1) {
    id
    isbn
    title
    author
    publisher
    year
    totalCopies
    availableCopies
  }
}
```

#### 3. Query Semua Anggota

```graphql
query {
  members {
    id
    memberId
    name
    email
    status
  }
}
```

#### 4. Query Peminjaman

```graphql
query {
  borrowings(memberId: "MEM001") {
    id
    borrowingId
    bookId
    memberId
    borrowDate
    dueDate
    status
  }
}
```

### Contoh Mutation GraphQL

#### 1. Membuat Buku Baru

```graphql
mutation {
  createBook(bookInput: {
    isbn: "978-0-123456-78-9"
    title: "Python Programming"
    author: "John Doe"
    publisher: "Tech Publisher"
    year: 2024
    totalCopies: 5
  }) {
    id
    isbn
    title
    availableCopies
  }
}
```

#### 2. Membuat Anggota Baru

```graphql
mutation {
  createMember(memberInput: {
    memberId: "MEM001"
    name: "Jane Smith"
    email: "jane@example.com"
    phone: "081234567890"
  }) {
    id
    memberId
    name
    email
  }
}
```

#### 3. Membuat Peminjaman

```graphql
mutation {
  createBorrowing(borrowingInput: {
    bookId: 1
    memberId: "MEM001"
  }) {
    id
    borrowingId
    bookId
    memberId
    borrowDate
    dueDate
    status
  }
}
```

#### 4. Mengembalikan Buku

```graphql
mutation {
  createReturn(returnInput: {
    borrowingId: "BOR-ABC12345"
  }) {
    id
    returnId
    borrowingId
    isLate
    daysLate
    status
  }
}
```

## 🧪 Testing

### Health Check

Cek status setiap service:

```bash
# Gateway
curl http://localhost:8000/health

# Individual Services
curl http://localhost:8001/health  # Book Service
curl http://localhost:8002/health  # Member Service
curl http://localhost:8003/health # Borrowing Service
curl http://localhost:8004/health # Return Service
```

### Testing Frontend

1. **Pastikan backend berjalan:**
   ```bash
   docker-compose ps
   ```

2. **Jalankan frontend:**
   ```bash
   cd frontend
   python -m http.server 8080
   ```

3. **Buka browser:**
   ```
   http://localhost:8080
   ```

4. **Test fitur:**
   - Sign Up / Sign In
   - Lihat daftar buku di dashboard
   - Pinjam buku dari card
   - Kembalikan buku dari card
   - Filter "Buku yang Saya Pinjam"
   - Cek denda di card (jika terlambat)

### Testing dengan GraphQL Playground

1. Buka browser dan akses: `http://localhost:8000/graphql`
2. Gunakan GraphQL Playground atau tool seperti Insomnia/Postman
3. Test query dan mutation seperti contoh di atas

**📖 Lihat `frontend/HOW_TO_RUN.md` untuk panduan lengkap menjalankan frontend.**

## 🔧 Troubleshooting

### Masalah: Database Connection Error

**Solusi:**
- Pastikan MySQL container sudah running
- Cek environment variables di `.env`
- Pastikan database sudah dibuat (book_db, member_db, borrowing_db, return_db)
- Jika menggunakan Docker Compose, database akan dibuat otomatis

### Masalah: Service Tidak Bisa Komunikasi

**Solusi:**
- Pastikan semua service sudah running
- Cek URL service di environment variables
- Pastikan network Docker sudah terhubung dengan benar

### Masalah: Port Already in Use

**Solusi:**
- Cek port yang digunakan: `netstat -an | grep <port>`
- Ubah port di `docker-compose.yml` atau environment variables
- Stop service yang menggunakan port tersebut

### Masalah: Import Error

**Solusi:**
- Pastikan semua dependencies sudah terinstall
- Gunakan virtual environment
- Cek Python version (harus 3.11+)

## 📝 Catatan Penting

1. **Database Schema**: Database tables akan dibuat otomatis saat service pertama kali dijalankan
2. **Service Communication**: Services berkomunikasi melalui HTTP/GraphQL
3. **Data Consistency**: Pastikan validasi dilakukan di setiap service
4. **Error Handling**: Implementasikan error handling yang proper di production

## 🔄 Alur Sistem

1. **Peminjaman Buku:**
   - User meminta peminjaman melalui Gateway
   - Gateway mengirim request ke Borrowing Service
   - Borrowing Service validasi member ke Member Service
   - Borrowing Service cek ketersediaan buku ke Book Service
   - Jika valid, peminjaman dibuat

2. **Pengembalian Buku:**
   - User mengembalikan buku melalui Gateway
   - Gateway mengirim request ke Return Service
   - Return Service mengambil data peminjaman dari Borrowing Service
   - Return Service cek keterlambatan
   - Return Service update status peminjaman

## 📞 Support




**Dibuat dengan ❤️ menggunakan Python dan FastAPI**

