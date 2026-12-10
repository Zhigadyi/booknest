"""Индексы выдач: просроченные (частичный по due_at) и по внешнему ключу book_id.

Revision ID: 0002
Revises: 0001
Обоснование и планы EXPLAIN ANALYZE — docs/lab8a/explain.txt.
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE INDEX loans_active_due_idx ON loans (due_at) WHERE returned_at IS NULL")
    op.execute("CREATE INDEX loans_book_id_idx ON loans (book_id)")


def downgrade() -> None:
    op.execute("DROP INDEX loans_book_id_idx")
    op.execute("DROP INDEX loans_active_due_idx")
