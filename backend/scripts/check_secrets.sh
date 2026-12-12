#!/usr/bin/env bash
# Проверка, что секреты не попали в репозиторий и его историю. Запуск из корня репозитория: backend/scripts/check_secrets.sh
set -uo pipefail
fail=0
echo "1) .env в индексе и во всей истории (любая ветка):"
if git log --all --name-only --pretty=format: | grep -E '(^|/)\.env$' | grep -q .; then echo "   НАЙДЕН .env в истории!"; fail=1; else echo "   нет"; fi
echo "2) .env в .gitignore:"; grep -qxF '.env' .gitignore && echo "   да" || { echo "   НЕТ"; fail=1; }
echo "3) похожие на секреты строки в отслеживаемых файлах (ключи, пароли в DSN, длинные hex):"
hits=$(git grep -nIE '(SECRET_KEY\s*=\s*[A-Za-z0-9+/_-]{16,}|postgres(ql)?(\+\w+)?://[^:/@\s]+:[^@\s"'"'"'$]{3,}@|[0-9a-f]{48,})' -- . ':!*.lock' ':!*package-lock.json' ':!docs/lab8a/explain.txt' | grep -viE 'CHANGE_ME|openapi:none|example|fromhex' || true)
if [ -n "$hits" ]; then echo "$hits" | sed 's/^/   /'; fail=1; else echo "   не найдено"; fi
echo "4) в .env.example пустой SECRET_KEY:"; grep -qE '^BOOKNEST_SECRET_KEY=$' backend/.env.example && echo "   да" || { echo "   НЕТ"; fail=1; }
exit $fail
