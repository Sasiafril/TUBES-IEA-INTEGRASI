-- Cross-platform SQL for adding/normalizing `role` column in members table
-- Usage: docker exec -i sasi_mysql mysql -uroot -prootpassword < scripts/manual_admin_seed.sql
-- Note: Now using member_db (Database per Service pattern)

USE member_db;

-- Add role column if missing and set default to MEMBER
ALTER TABLE members ADD COLUMN IF NOT EXISTS `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';

-- Normalize existing values to uppercase (ADMIN/MEMBER)
UPDATE members SET role = UPPER(role) WHERE role IS NOT NULL;

-- Ensure enum allowed values are uppercase and default is MEMBER
ALTER TABLE members MODIFY COLUMN `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';

-- End
