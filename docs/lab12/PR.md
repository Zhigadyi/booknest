# ЛР 12 — Развёртывание на VPS за Nginx с HTTPS

Ветка `lab-12/deploy` → `main`.

## Что в PR
- `docker-compose.prod.yml`: порты 80/443 (только у `web`), конфигурация Nginx из `deploy/nginx.prod.conf.template` (редирект HTTP→HTTPS, TLS 1.2/1.3, HSTS, `X-Content-Type-Options`, `X-Frame-Options`, CSP, gzip, кэш ассетов, `/health`), контейнер `certbot` с автопродлением, перечитывание конфигурации раз в 6 ч.
- Ротация журналов (3×10 МБ) и `restart: unless-stopped` для всех сервисов.
- `deploy/`: `bootstrap-server.sh` (обновление, Docker, SSH только по ключу, ufw 22/80/443, fail2ban), `init-letsencrypt.sh`, `deploy.sh` (проверка секрета → дамп → `git pull` → сборка → `up --wait`), `backup.sh` (ротация), `restore-check.sh` (восстановление в тестовую базу), `seed-demo.sh` (демо-данные + библиотекарь и читатель).
- `create_user.py --password-env` для неинтерактивного создания учётных записей.
- `docs/deployment.md` — runbook (подготовка, переменные, запуск, обновление, бэкап/восстановление, диагностика с «первыми тремя командами», чек-лист безопасности).

## Честные оговорки
**Развёртывания на VPS я не выполнял:** у меня нет сервера, домена и SSH-доступа, а в среде закрыт Docker Hub. Поэтому в PR **нет** публичного адреса, скриншотов, Lighthouse, подтверждения сертификата и записи повторного развёртывания — их нужно получить на вашем сервере по `docs/deployment.md` и приложить. В README адрес оставлен placeholder'ом.
Проверено: `docker compose config` для базового и prod-файлов; `bash -n` всех скриптов; цикл дамп → восстановление в тестовую базу → сверка (30 книг / 10 пользователей / 20 выдач) и ротация копий — на локальной PostgreSQL 16 теми же командами `pg_dump -Fc`/`pg_restore` (`docs/lab12/backup-check.txt`). **Не проверено:** сами скрипты в связке с контейнерами (`docker compose exec`), `nginx -t` для prod-шаблона, выпуск сертификата, `!override` в compose (нужен Compose ≥ 2.24, на сервере ставится свежий), CSP на реальном клиенте (при блокировке ресурсов ослабьте политику в шаблоне).

## Чек-лист перед защитой
1. Выполнить разделы 1–4 runbook, вписать домен в README. 2. Пройти сценарий с телефона. 3. `bash deploy/backup.sh && bash deploy/restore-check.sh …`. 4. Внести правку, выполнить `bash deploy/deploy.sh`. 5. Lighthouse и скриншоты в `docs/lab12/`.

Не сделаны дополнительные задания (деплой из CI, cron-настройка выполняется вручную по runbook, uptime-скриншот, Lighthouse ≥ 90).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01W4P26jh3N5dhnbT7SJLQMD
