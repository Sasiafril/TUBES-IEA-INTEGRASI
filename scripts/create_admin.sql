-- Script untuk membuat akun admin
-- Usage: docker exec -i sasi_mysql mysql -uroot -prootpassword < scripts/create_admin.sql
-- Atau: docker exec -i sasi_mysql mysql -uroot -prootpassword member_db < scripts/create_admin.sql

USE member_db;

-- Pastikan kolom role ada
ALTER TABLE members ADD COLUMN IF NOT EXISTS `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';

-- Hapus admin lama jika ada (untuk reset)
DELETE FROM members WHERE member_id = 'admin';

-- Buat akun admin baru
-- Password: admin123 (akan di-hash menggunakan pbkdf2_sha256)
-- Hash untuk "admin123": $pbkdf2-sha256$29000$... (akan di-generate oleh aplikasi)
-- Untuk sekarang kita buat dulu tanpa password, lalu update via GraphQL atau aplikasi

INSERT INTO members (
    member_id, 
    name, 
    email, 
    role, 
    status, 
    is_active,
    password_hash
) VALUES (
    'admin',
    'Administrator',
    'admin@library.com',
    'ADMIN',
    'active',
    1,
    NULL  -- Password akan di-set via aplikasi
) ON DUPLICATE KEY UPDATE
    name = 'Administrator',
    email = 'admin@library.com',
    role = 'ADMIN',
    status = 'active',
    is_active = 1;

-- Catatan: Password harus di-set melalui aplikasi menggunakan set_password method
-- Atau melalui GraphQL mutation updateMember dengan password baru

