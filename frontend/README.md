# Frontend - Sistem Peminjaman Buku

Frontend HTML sederhana untuk mengakses sistem peminjaman buku melalui GraphQL API.

## 🚀 Cara Menggunakan

### 1. Pastikan Backend Berjalan

Pastikan semua microservices sudah berjalan:

```bash
docker-compose up
```

Atau jika menjalankan manual, pastikan:
- GraphQL Gateway berjalan di `http://localhost:8000`
- Semua services berjalan dengan baik

### 2. Buka Frontend

Ada beberapa cara untuk membuka frontend:

#### Opsi A: Menggunakan Live Server (VS Code)
1. Install extension "Live Server" di VS Code
2. Klik kanan pada `index.html`
3. Pilih "Open with Live Server"

#### Opsi B: Menggunakan Python HTTP Server
```bash
cd frontend
python -m http.server 8080
```
Kemudian buka browser: `http://localhost:8080`

#### Opsi C: Menggunakan Node.js HTTP Server
```bash
cd frontend
npx http-server -p 8080
```
Kemudian buka browser: `http://localhost:8080`

#### Opsi D: Langsung Buka File
Buka file `index.html` langsung di browser (beberapa fitur mungkin tidak berfungsi karena CORS)

### 3. Menggunakan Aplikasi

Frontend memiliki 4 tab utama:

1. **📖 Buku** - Tambah dan lihat daftar buku
2. **👥 Anggota** - Daftarkan dan lihat anggota
3. **📥 Peminjaman** - Pinjam buku dan lihat daftar peminjaman
4. **📤 Pengembalian** - Kembalikan buku dan lihat riwayat

## ⚠️ Catatan Penting

### CORS (Cross-Origin Resource Sharing)

Jika Anda membuka file HTML langsung (tanpa server), Anda mungkin akan mengalami error CORS. Untuk mengatasi ini:

1. **Gunakan HTTP Server** (disarankan) - seperti Live Server atau Python HTTP Server
2. **Atau** tambahkan CORS headers di backend (tidak disarankan untuk production)

### Konfigurasi URL

Jika GraphQL Gateway berjalan di port yang berbeda, edit file `app.js`:

```javascript
const GRAPHQL_URL = 'http://localhost:8000/graphql';
```

Ubah sesuai dengan URL gateway Anda.

## 🎨 Fitur

- ✅ UI modern dan responsive
- ✅ Manajemen buku (tambah, lihat)
- ✅ Manajemen anggota (daftar, lihat)
- ✅ Peminjaman buku
- ✅ Pengembalian buku dengan deteksi keterlambatan
- ✅ Real-time feedback dengan pesan sukses/error
- ✅ Auto-refresh data setelah operasi

## 🔧 Troubleshooting

### Error: "Failed to fetch"
- Pastikan backend sudah berjalan
- Cek URL GraphQL Gateway di `app.js`
- Pastikan tidak ada masalah CORS (gunakan HTTP server)

### Data tidak muncul
- Cek console browser (F12) untuk melihat error
- Pastikan GraphQL Gateway dapat diakses
- Pastikan database sudah terisi data

### CORS Error
- Gunakan HTTP server untuk menjalankan frontend
- Jangan buka file HTML langsung dari file system

## 📝 Catatan

Frontend ini adalah contoh sederhana untuk demonstrasi. Untuk production, disarankan:
- Menggunakan framework modern (React, Vue, dll)
- Menambahkan authentication/authorization
- Menambahkan error handling yang lebih robust
- Menambahkan loading states
- Menambahkan pagination untuk data besar

