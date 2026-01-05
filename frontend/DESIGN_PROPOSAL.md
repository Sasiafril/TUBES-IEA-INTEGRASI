# 🎨 Rancangan Dashboard Frontend - Sistem Peminjaman Buku

## 📋 Overview

Dashboard utama akan menampilkan daftar semua buku dengan card design yang modern, dan setiap card memiliki tombol untuk **Pinjam** dan **Kembalikan** buku.

---

## 🏗️ Struktur Halaman

### **Layout Utama**

```
┌─────────────────────────────────────────────────────────┐
│  HEADER                                                  │
│  📚 Sistem Peminjaman Buku                              │
│  Perpustakaan Digital - Microservices Architecture      │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│  NAVIGATION TABS                                        │
│  [Dashboard] [Anggota] [Peminjaman] [Pengembalian]      │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│  DASHBOARD CONTENT                                      │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Search & Filter Bar                            │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │  CARD 1  │  │  CARD 2  │  │  CARD 3  │            │
│  │  Buku    │  │  Buku    │  │  Buku    │            │
│  └──────────┘  └──────────┘  └──────────┘            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │  CARD 4  │  │  CARD 5  │  │  CARD 6  │            │
│  │  Buku    │  │  Buku    │  │  Buku    │            │
│  └──────────┘  └──────────┘  └──────────┘            │
└─────────────────────────────────────────────────────────┘
```

---

## 🎴 Design Card Buku

### **Card Layout**

```
┌─────────────────────────────────────┐
│  [Cover Image Placeholder]          │
│  ┌───────────────────────────────┐  │
│  │  📖                            │  │
│  └───────────────────────────────┘  │
│                                     │
│  📚 Judul Buku                      │
│  ✍️  Penulis                        │
│  🏢 Penerbit | 📅 Tahun            │
│  📖 ISBN: 123-456-789               │
│                                     │
│  ┌─────────────────────────────┐   │
│  │  Tersedia: 3 dari 5 eksemplar │   │
│  └─────────────────────────────┘   │
│                                     │
│  ┌──────────────┐  ┌──────────────┐│
│  │  📥 PINJAM   │  │  📤 KEMBALI  ││
│  └──────────────┘  └──────────────┘│
└─────────────────────────────────────┘
```

### **Card States**

1. **Available (Tersedia)**
   - Badge hijau: "Tersedia: X eksemplar"
   - Tombol PINJAM: Aktif (biru)
   - Tombol KEMBALI: Disabled (abu-abu)

2. **Unavailable (Tidak Tersedia)**
   - Badge merah: "Tidak Tersedia"
   - Tombol PINJAM: Disabled (abu-abu)
   - Tombol KEMBALI: Aktif (hijau) - jika user sudah pinjam

3. **User's Borrowed Book**
   - Badge kuning: "Sedang Dipinjam"
   - Tombol PINJAM: Disabled
   - Tombol KEMBALI: Aktif (hijau)

---

## 🎨 Visual Design

### **Color Scheme**
- **Primary**: Purple-Blue Gradient (#667eea → #764ba2)
- **Success/Green**: #4caf50 (untuk tombol kembalikan, badge tersedia)
- **Warning/Yellow**: #ff9800 (untuk status dipinjam)
- **Danger/Red**: #f44336 (untuk badge tidak tersedia)
- **Card Background**: White dengan shadow
- **Card Hover**: Slight elevation dan border highlight

### **Typography**
- **Header**: Bold, 24px
- **Book Title**: Bold, 18px
- **Author/Details**: Regular, 14px
- **Buttons**: Semi-bold, 14px

### **Spacing**
- Card padding: 20px
- Card margin: 15px
- Grid gap: 20px
- Button padding: 12px 24px

---

## 🔧 Fitur & Interaksi

### **1. Search & Filter Bar**
- **Search Input**: Cari berdasarkan judul, penulis, atau ISBN
- **Filter Dropdown**: 
  - Semua Buku
  - Tersedia
  - Tidak Tersedia
  - Buku yang Saya Pinjam

### **2. Card Buku**

#### **Tombol PINJAM**
- **Action**: 
  1. Muncul modal/form untuk input ID Anggota
  2. Validasi: Cek apakah anggota valid
  3. Validasi: Cek apakah buku tersedia
  4. Submit ke Borrowing Service
  5. Update card status
  6. Show success message

- **State**:
  - Active: Jika buku tersedia
  - Disabled: Jika tidak tersedia atau sudah dipinjam user

#### **Tombol KEMBALIKAN**
- **Action**:
  1. Muncul modal untuk konfirmasi
  2. Input Borrowing ID (atau auto-detect dari buku yang dipinjam user)
  3. Submit ke Return Service
  4. Cek keterlambatan
  5. Update card status
  6. Show success message dengan info denda (jika ada)

- **State**:
  - Active: Jika user sudah meminjam buku ini
  - Disabled: Jika user belum meminjam

### **3. Modal Dialog**

#### **Modal Pinjam Buku**
```
┌─────────────────────────────────────┐
│  📥 Pinjam Buku                     │
│  ─────────────────────────────────  │
│                                     │
│  Judul: [Laut Bercerita]           │
│  Penulis: [Leila Chudori]          │
│                                     │
│  ID Anggota: [________]            │
│                                     │
│  [Batal]  [Pinjam Buku]            │
└─────────────────────────────────────┘
```

#### **Modal Kembalikan Buku**
```
┌─────────────────────────────────────┐
│  📤 Kembalikan Buku                 │
│  ─────────────────────────────────  │
│                                     │
│  Judul: [Laut Bercerita]           │
│  ID Peminjaman: [BOR-XXXXXX]       │
│                                     │
│  ⚠️  Keterlambatan: 2 hari         │
│  💰 Denda: Rp 10.000               │
│                                     │
│  [Batal]  [Kembalikan Buku]        │
└─────────────────────────────────────┘
```

---

## 📱 Responsive Design

### **Desktop (> 1024px)**
- Grid: 3-4 kolom
- Card width: ~300px
- Full search bar

### **Tablet (768px - 1024px)**
- Grid: 2 kolom
- Card width: ~350px
- Full search bar

### **Mobile (< 768px)**
- Grid: 1 kolom
- Card width: 100%
- Stacked layout
- Search bar full width

---

## 🔄 User Flow

### **Flow Pinjam Buku**
1. User melihat daftar buku di dashboard
2. User klik tombol "PINJAM" di card buku
3. Modal muncul, user input ID Anggota
4. User klik "Pinjam Buku"
5. System validasi:
   - Anggota valid?
   - Buku tersedia?
6. Jika valid → Create borrowing
7. Card update: Status berubah, tombol PINJAM disabled
8. Success message muncul

### **Flow Kembalikan Buku**
1. User melihat buku yang dipinjam (filter: "Buku yang Saya Pinjam")
2. User klik tombol "KEMBALIKAN"
3. Modal muncul dengan info:
   - Detail buku
   - Borrowing ID
   - Info keterlambatan (jika ada)
4. User konfirmasi
5. System:
   - Create return record
   - Update borrowing status
   - Update book availability
   - Calculate fine (jika terlambat)
6. Card update: Status berubah, tombol KEMBALIKAN disabled
7. Success message dengan info denda (jika ada)

---

## 📊 Data yang Ditampilkan di Card

### **Informasi Buku**
- ✅ Judul Buku
- ✅ Penulis
- ✅ Penerbit (jika ada)
- ✅ Tahun Terbit (jika ada)
- ✅ ISBN
- ✅ Status Ketersediaan (Tersedia/Tidak Tersedia)
- ✅ Jumlah Tersedia (X dari Y eksemplar)

### **Informasi Tambahan (jika user sudah pinjam)**
- ✅ Borrowing ID
- ✅ Tanggal Pinjam
- ✅ Jatuh Tempo
- ✅ Status (On Time / Overdue)
- ✅ Hari Terlambat (jika ada)

---

## 🎯 Tab Navigation

### **Tab 1: Dashboard** (Default/Active)
- Daftar semua buku dengan card
- Search & Filter
- Tombol Pinjam/Kembalikan di setiap card

### **Tab 2: Anggota**
- Form daftar anggota baru
- Daftar semua anggota (table)

### **Tab 3: Peminjaman**
- Form pinjam buku (alternatif dari card)
- Daftar semua peminjaman (table)

### **Tab 4: Pengembalian**
- Form kembalikan buku (alternatif dari card)
- Riwayat pengembalian (table)

---

## 💡 Fitur Tambahan (Optional)

1. **Quick Actions**
   - Button "Pinjam Cepat" dengan ID Anggota yang sudah tersimpan
   - History peminjaman user

2. **Notifications**
   - Toast notification untuk setiap action
   - Warning untuk buku yang akan jatuh tempo

3. **Book Details Modal**
   - Klik card untuk lihat detail lengkap
   - Deskripsi buku
   - Riwayat peminjaman

4. **Sorting**
   - Sort by: Judul, Penulis, Tahun, Ketersediaan

---

## ✅ Checklist Implementasi

- [ ] Redesign dashboard dengan card layout
- [ ] Implement search & filter functionality
- [ ] Add tombol PINJAM di setiap card
- [ ] Add tombol KEMBALIKAN di setiap card
- [ ] Create modal untuk pinjam buku
- [ ] Create modal untuk kembalikan buku
- [ ] Implement card state management (available/unavailable/borrowed)
- [ ] Add responsive design (mobile/tablet/desktop)
- [ ] Update card setelah action (pinjam/kembalikan)
- [ ] Add loading states
- [ ] Add error handling
- [ ] Add success/error notifications
- [ ] Test semua flow

---

## 🎨 Mockup Preview

**Desktop View:**
```
┌──────────────────────────────────────────────────────────────┐
│  📚 Sistem Peminjaman Buku                                   │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  🔍 [Search buku...]  [Filter: Semua ▼]              │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 📖       │  │ 📖       │  │ 📖       │  │ 📖       │   │
│  │ Judul    │  │ Judul    │  │ Judul    │  │ Judul    │   │
│  │ Penulis  │  │ Penulis  │  │ Penulis  │  │ Penulis  │   │
│  │ ✅ Tersedia│ │ ❌ Tidak │  │ ⚠️ Dipinjam│ │ ✅ Tersedia│  │
│  │ [PINJAM] │  │ [PINJAM] │  │ [KEMBALI]│ │ [PINJAM] │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## ❓ Questions untuk Konfirmasi

1. **Apakah perlu menyimpan ID Anggota di localStorage** untuk quick action pinjam?
2. **Apakah perlu menampilkan cover image** atau cukup placeholder icon?
3. **Apakah perlu fitur "Buku yang Saya Pinjam"** di filter?
4. **Apakah perlu menampilkan denda langsung di card** untuk buku yang terlambat?
5. **Apakah perlu pagination** untuk daftar buku yang banyak?

---

**Silakan review rancangan ini dan berikan feedback sebelum saya implementasi!** 🚀

