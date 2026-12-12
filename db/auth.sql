-- Часть схемы ЛР 9 (то же, что делает миграция 0003) — для сверки с pg_dump в scripts/check_migrations_sql.py
ALTER TABLE users ADD COLUMN password_hash text NOT NULL DEFAULT '!';
ALTER TABLE users ADD COLUMN role text NOT NULL DEFAULT 'member';
ALTER TABLE users ADD CONSTRAINT users_role_chk CHECK (role IN ('member', 'librarian'));
ALTER TABLE users ADD COLUMN is_active boolean NOT NULL DEFAULT true;
