"""Аутентификация: роль, хеш пароля, флаг активности у users.

Revision ID: 0003
Revises: 0002
Миграция с преобразованием данных: у уже существующих читателей пароля нет, поэтому им ставится заведомо
невалидный хеш '!' (bcrypt-хеш никогда не равен '!'), войти они не смогут, пока не получат пароль (scripts/create_user.py).
Значение '!' оставлено и как DEFAULT: строка, созданная в обход приложения (например, db/seed.sql), получается
заблокированной, а не «без пароля, но пускает».
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN password_hash text NOT NULL DEFAULT '!'")
    op.execute("ALTER TABLE users ADD COLUMN role text NOT NULL DEFAULT 'member'")
    op.execute("ALTER TABLE users ADD CONSTRAINT users_role_chk CHECK (role IN ('member', 'librarian'))")
    op.execute("ALTER TABLE users ADD COLUMN is_active boolean NOT NULL DEFAULT true")


def downgrade() -> None:
    op.execute("ALTER TABLE users DROP COLUMN is_active")
    op.execute("ALTER TABLE users DROP CONSTRAINT users_role_chk")
    op.execute("ALTER TABLE users DROP COLUMN role")
    op.execute("ALTER TABLE users DROP COLUMN password_hash")
