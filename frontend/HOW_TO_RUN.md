# 🚀 Cara Menjalankan Frontend

## Prasyarat

1. **Backend sudah berjalan** (docker-compose up)
2. **Python 3.x** atau **Node.js** terinstall

## Langkah-langkah

### 1. Pastikan Backend Berjalan

```bash
# Di folder root project
docker-compose up
```

Tunggu sampai semua service status "Up". Cek dengan:
```bash
docker-compose ps
```

Atau test di browser: `http://localhost:8000/health`

### 2. Jalankan Frontend dengan HTTP Server

**⚠️ PENTING:** Jangan buka file HTML langsung (file://). Harus menggunakan HTTP server!

#### Opsi A: Python HTTP Server (Recommended)

```bash
cd frontend
python -m http.server 8080
```

#### Opsi B: Node.js HTTP Server

```bash
cd frontend
npx http-server -p 8080
```

#### Opsi C: VS Code Live Server

1. Install extension "Live Server" di VS Code
2. Klik kanan pada `index.html`
3. Pilih "Open with Live Server"

### 3. Buka Browser

Buka browser dan akses:
```
http://localhost:8080
```

## 🎯 Fitur yang Bisa Dicoba

### 1. Authentication
- Klik tombol "Masuk / Daftar" di header
- **Daftar**: Buat akun anggota baru
- **Masuk**: Login dengan ID Anggota yang sudah terdaftar

### 2. Dashboard
- Lihat daftar semua buku dalam card layout
- **Search**: Cari buku berdasarkan judul, penulis, atau ISBN
- **Filter**: 
  - Semua Buku
  - Tersedia
  - Tidak Tersedia
  - **Buku yang Saya Pinjam** (hanya muncul jika sudah login)

### 3. Pinjam Buku
- Klik tombol **"📥 PINJAM"** di card buku
- Modal akan muncul dengan ID Anggota sudah terisi (jika sudah login)
- Klik "Pinjam Buku"
- Card akan update: tombol PINJAM disabled, status berubah

### 4. Kembalikan Buku
- Setelah pinjam buku, filter ke **"Buku yang Saya Pinjam"**
- Klik tombol **"📤 KEMBALI"** di card buku yang dipinjam
- Modal akan muncul dengan:
  - Info buku
  - Info peminjaman
  - **Info denda** (jika terlambat)
- Klik "Kembalikan Buku"

### 5. Denda
- Jika buku terlambat dikembalikan, denda akan muncul:
  - Di card buku (filter "Buku yang Saya Pinjam")
  - Di modal kembalikan buku
- Denda: **Rp 5.000 per hari** keterlambatan

### 6. Pagination
- Jika ada lebih dari 12 buku, pagination akan muncul di bawah
- Klik "Sebelumnya" atau "Selanjutnya" untuk navigasi

## 🔧 Troubleshooting

### Frontend tidak bisa connect ke backend

1. **Cek backend berjalan:**
   ```bash
   docker-compose ps
   ```

2. **Test health endpoint:**
   Buka: `http://localhost:8000/health`
   Harus return: `{"status": "healthy"}`

3. **Pastikan frontend dijalankan melalui HTTP server:**
   - ❌ Jangan: `file:///C:/path/to/index.html`
   - ✅ Harus: `http://localhost:8080`

### Error "Failed to fetch"

- Pastikan backend sudah berjalan
- Pastikan frontend dijalankan melalui HTTP server
- Cek browser console (F12) untuk detail error
- Lihat file `CHECK_BACKEND.md` untuk troubleshooting lengkap

### Cover image tidak muncul

- Saat ini menggunakan placeholder emoji 📖
- Untuk menambahkan cover image, edit field `coverImage` di database atau tambahkan di form tambah buku

## 📝 Catatan

- **Session**: Data user tersimpan di localStorage browser
- **Cover Image**: Saat ini menggunakan placeholder. Untuk menambahkan cover image, edit database atau tambahkan field di form
- **Denda**: Dihitung otomatis: Rp 5.000 per hari keterlambatan
- **Pagination**: Menampilkan 12 buku per halaman

## 🎉 Selamat Mencoba!

Setelah semua berjalan, Anda bisa:
- Daftar/Masuk sebagai anggota
- Lihat daftar buku di dashboard
- Pinjam dan kembalikan buku langsung dari card
- Lihat denda jika terlambat
- Filter buku yang dipinjam

