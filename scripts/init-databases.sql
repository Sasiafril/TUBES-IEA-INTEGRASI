-- Initialize separate databases for each microservice
-- This script runs automatically when MySQL container starts for the first time

-- Create database for book-service
CREATE DATABASE IF NOT EXISTS book_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create database for member-service
CREATE DATABASE IF NOT EXISTS member_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create database for borrowing-service
CREATE DATABASE IF NOT EXISTS borrowing_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create database for return-service
CREATE DATABASE IF NOT EXISTS return_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Grant privileges to library_user for all databases
GRANT ALL PRIVILEGES ON book_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON member_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON borrowing_db.* TO 'library_user'@'%';
GRANT ALL PRIVILEGES ON return_db.* TO 'library_user'@'%';

FLUSH PRIVILEGES;

