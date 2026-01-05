# Troubleshooting - Failed to Fetch

Jika Anda mengalami error "Failed to fetch", ikuti langkah-langkah berikut:

## 🔍 Langkah 1: Test Koneksi

Buka file `test-connection.html` di browser untuk mengecek koneksi:

```bash
# Di folder frontend
python -m http.server 8080
# atau
npx http-server -p 8080
```

Kemudian buka: `http://localhost:8080/test-connection.html`

Klik tombol "Test Semua" untuk melihat detail error.

## ✅ Langkah 2: Pastikan Backend Berjalan

### Cek dengan Docker Compose

```bash
docker-compose ps
```

Semua service harus berstatus "Up".

### Cek Health Endpoint

Buka browser dan akses:
- `http://localhost:8000/health` - Harus return `{"status": "healthy"}`
- `http://localhost:8001/health` - Book Service
- `http://localhost:8002/health` - Member Service
- `http://localhost:8003/health` - Borrowing Service
- `http://localhost:8004/health` - Return Service

Jika tidak bisa diakses, backend belum berjalan.

### Restart Backend

```bash
docker-compose down
docker-compose up --build
```

## 🌐 Langkah 3: Cek CORS

Pastikan frontend dijalankan melalui HTTP server, BUKAN langsung buka file HTML.

### ❌ SALAH:
```
file:///C:/path/to/frontend/index.html
```

### ✅ BENAR:
```
http://localhost:8080/index.html
```

### Cara Menjalankan HTTP Server:

**Opsi 1: Python**
```bash
cd frontend
python -m http.server 8080
```

**Opsi 2: Node.js**
```bash
cd frontend
npx http-server -p 8080
```

**Opsi 3: VS Code Live Server**
- Install extension "Live Server"
- Klik kanan `index.html` → "Open with Live Server"

## 🔧 Langkah 4: Cek Browser Console

1. Buka browser console (F12)
2. Buka tab "Console"
3. Lihat error message yang muncul
4. Screenshot atau copy error message

Error yang mungkin muncul:
- `CORS policy: No 'Access-Control-Allow-Origin' header` → CORS issue
- `Failed to fetch` → Backend tidak berjalan atau network issue
- `Connection refused` → Port tidak terbuka

## 🐛 Langkah 5: Debugging

### Test dengan curl

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test GraphQL query
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{"query": "{ books { id title } }"}'
```

Jika curl berhasil tapi browser tidak, kemungkinan masalah CORS.

### Cek Log Docker

```bash
docker-compose logs gateway
docker-compose logs book-service
```

Lihat apakah ada error di log.

## 📝 Langkah 6: Verifikasi Konfigurasi

### Cek URL di frontend/app.js

```javascript
const GRAPHQL_URL = 'http://localhost:8000/graphql';
```

Pastikan URL ini sesuai dengan port gateway Anda.

### Cek CORS di backend

Pastikan semua service memiliki CORS middleware:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🚨 Masalah Umum

### 1. Port 8000 sudah digunakan

```bash
# Cek port yang digunakan
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Mac/Linux

# Ubah port di docker-compose.yml jika perlu
```

### 2. Firewall memblokir

- Nonaktifkan firewall sementara untuk testing
- Atau tambahkan exception untuk port 8000

### 3. Backend crash saat startup

```bash
# Lihat log error
docker-compose logs

# Cek apakah database sudah siap
docker-compose logs mysql
```

### 4. Database connection error

Pastikan MySQL container sudah running:
```bash
docker-compose ps mysql
```

## 💡 Quick Fix

Jika semua langkah di atas sudah dicoba, coba:

1. **Restart semua:**
   ```bash
   docker-compose down -v
   docker-compose up --build
   ```

2. **Clear browser cache:**
   - Tekan Ctrl+Shift+Delete
   - Clear cache dan cookies

3. **Coba browser lain:**
   - Chrome
   - Firefox
   - Edge

4. **Cek network tab di browser:**
   - F12 → Network tab
   - Lihat request ke `/graphql`
   - Cek status code dan response

## 📞 Masih Bermasalah?

Jika masih error setelah semua langkah di atas:

1. Screenshot error di browser console
2. Screenshot hasil `test-connection.html`
3. Copy output dari `docker-compose logs`
4. Beritahu saya detail error yang muncul

