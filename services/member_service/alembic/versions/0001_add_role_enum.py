"""add role enum to members table

Revision ID: 0001_add_role_enum
Revises: 
Create Date: 2025-12-26 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_add_role_enum'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add column if missing and ensure values and enum set are uppercase (ADMIN/MEMBER)
    # Use information_schema check to avoid using non-portable `IF NOT EXISTS` syntax
    conn = op.get_bind()
    res = conn.execute(sa.text("SELECT COUNT(*) as cnt FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME='members' AND COLUMN_NAME='role'"))
    cnt = res.scalar() if hasattr(res, 'scalar') else (res.fetchone()[0] if res.rowcount else 0)
    if not cnt:
        op.execute("ALTER TABLE members ADD COLUMN `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';")
    # Normalize existing data to uppercase and ensure enum is defined as uppercase
    op.execute("UPDATE members SET role = UPPER(role) WHERE role IS NOT NULL;")
    op.execute("ALTER TABLE members MODIFY COLUMN `role` ENUM('ADMIN','MEMBER') NOT NULL DEFAULT 'MEMBER';")


def downgrade() -> None:
    # Dropping the column will remove role data.
    op.execute("ALTER TABLE members DROP COLUMN IF EXISTS `role`;")
