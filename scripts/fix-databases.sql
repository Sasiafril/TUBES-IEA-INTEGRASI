-- Fix databases and privileges for Database per Service pattern
-- Usage: docker exec -i sasi_mysql mysql -uroot -prootpassword < scripts/fix-databases.sql

-- Create databases if not exists
CREATE DATABASE IF NOT EXISTS book_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS member_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS borrowing_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS return_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Grant privileges to library_user for all databases
GRANT ALL PRIVILEGES ON book_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON member_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON borrowing_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON return_db.* TO 'library_user'@'%';

FLUSH PRIVILEGES;

-- Verify
SELECT 'Databases created and privileges granted successfully!' AS status;

