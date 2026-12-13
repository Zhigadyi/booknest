# Runbook: развёртывание и эксплуатация BookNest

Схема: интернет → **Nginx (контейнер `web`, порты 80/443)** → `api` (FastAPI, только внутри сети compose) → `db` (PostgreSQL, только внутри сети compose, данные в томе `booknest_pgdata`). Сертификат Let's Encrypt обновляет контейнер `certbot`.

## 0. Что понадобится
VPS с Ubuntu 22.04/24.04 (1 ГБ ОЗУ достаточно), публичный IPv4, домен или поддомен с A-записью на IP сервера, SSH-ключ на вашем компьютере (`ssh-keygen -t ed25519`).

## 1. Подготовка сервера (один раз)
1. Добавьте свой ключ: `ssh-copy-id root@<IP>` (или через панель хостинга). **Проверьте вход по ключу во втором терминале.**
2. Склонируйте репозиторий и запустите подготовку:
   ```bash
   ssh root@<IP>
   git clone <URL репозитория> /opt/booknest && cd /opt/booknest
   bash deploy/bootstrap-server.sh
   ```
   Скрипт: обновляет систему; ставит Docker и Compose из официального репозитория; **отключает вход по паролю** (`PasswordAuthentication no`, root — только по ключу); включает ufw (**разрешены только 22, 80, 443**); ставит fail2ban и автообновления безопасности.
3. Проверка: `ufw status verbose`, `sshd -T | grep -E 'passwordauthentication|permitrootlogin'` (должно быть `no` / `prohibit-password`), `docker compose version`.
   Docker обходит правила ufw для опубликованных портов, поэтому в compose порты публикует **только** `web` (80, 443); `db` и `api` портов не публикуют (проверка: `ss -tlnp` — слушают только 22, 80, 443, а с вашего компьютера `nmap -p 5432,8000 <IP>` показывает closed/filtered).

## 2. Домен
Создайте A-запись `<поддомен>` → IP сервера. Проверка (с любой машины): `dig +short <домен>` — должен вернуть IP сервера. Выпуск сертификата без правильной записи не удастся.

## 3. Переменные окружения (`/opt/booknest/.env`)
`cp .env.example .env && chmod 600 .env`, затем заполнить. Файл существует **только на сервере**, в git не попадает (`.gitignore`).

| Переменная | Обязательна | Назначение |
|---|---|---|
| `POSTGRES_USER`, `POSTGRES_DB` | да | пользователь и имя БД (можно оставить `booknest`) |
| `POSTGRES_PASSWORD` | да | пароль БД: `openssl rand -hex 16` (без `@ : / ? # %`) |
| `BOOKNEST_SECRET_KEY` | да | подпись токенов, **новый для сервера**, не из разработки: `openssl rand -hex 32` |
| `DOMAIN` | да | публичное имя, например `books.example.edu` |
| `LETSENCRYPT_EMAIL` | да | e-mail для уведомлений об истечении сертификата |
| `BOOKNEST_CORS_ORIGINS` | нет | `[]` — один origin, CORS не нужен |
| `BOOKNEST_LOG_LEVEL`, `BOOKNEST_ACCESS_TOKEN_MINUTES`, `BOOKNEST_REFRESH_TOKEN_DAYS` | нет | см. `.env.example` |
| `DEMO_*` | нет | e-mail и пароли двух демо-учётных записей (публикуются в README) |
| `BACKUP_DIR`, `BACKUP_KEEP` | нет | каталог копий (`backups`) и число хранимых копий (14) |

## 4. Первый запуск и HTTPS
```bash
cd /opt/booknest
bash deploy/init-letsencrypt.sh     # временный сертификат → старт стека → настоящий сертификат → reload
bash deploy/seed-demo.sh            # демо-данные и две учётные записи (библиотекарь, читатель)
```
Миграции применяет сам `api` при каждом старте (`alembic upgrade head` в `docker-entrypoint.sh`). Проверка:
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml ps        # все сервисы Up/healthy
curl -I http://<домен>        # 301 → https://<домен>/
curl -I https://<домен>       # 200, заголовок strict-transport-security
curl -fsS https://<домен>/health
curl -s -o /dev/null -w '%{http_code}\n' https://<домен>/books/42     # 200 (SPA)
echo | openssl s_client -connect <домен>:443 -servername <домен> 2>/dev/null | openssl x509 -noout -dates -issuer
```
Продление: контейнер `certbot` дважды в сутки выполняет `certbot renew` (обновляет, когда осталось <30 дней), `web` раз в 6 часов перечитывает конфигурацию. Проверка без реального продления: `docker compose -f docker-compose.yml -f docker-compose.prod.yml run --rm --entrypoint certbot certbot renew --dry-run`.

## 5. Обновление (повторное развёртывание)
```bash
cd /opt/booknest && bash deploy/deploy.sh
```
Скрипт: проверяет `.env` (секрет задан и ≥32 символов) → делает дамп БД (`pre-deploy`) → `git pull --ff-only` → `docker compose build` → `up -d --wait` (ждёт healthcheck; `api` применяет новые миграции) → печатает `ps`, `/health`, версию коммита.
Откат кода: `git checkout <предыдущий коммит> && bash deploy/deploy.sh` (откат схемы — только если миграция обратима: `docker compose exec api alembic downgrade -1`; иначе восстановление из дампа, п. 6).

## 6. Резервное копирование и восстановление
- Создать копию: `bash deploy/backup.sh` → `backups/booknest-<дата>-daily.dump` (формат custom, права 600, хранятся последние `BACKUP_KEEP`).
- По расписанию (ежедневно в 03:15, `crontab -e` от root):
  `15 3 * * * cd /opt/booknest && bash deploy/backup.sh >> /var/log/booknest-backup.log 2>&1`
- **Проверить копию** (восстановление в отдельную базу, рабочая не затрагивается): `bash deploy/restore-check.sh backups/<файл>.dump` — сравнивает число книг/пользователей/выдач в копии и в рабочей базе, затем удаляет тестовую базу.
- Восстановить рабочую базу (аварийно!): 
  ```bash
  docker compose stop api web
  docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "DROP DATABASE $POSTGRES_DB" -c "CREATE DATABASE $POSTGRES_DB"'
  docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --exit-on-error' < backups/<файл>.dump
  docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
  ```
- Копии лежат на том же сервере: периодически копируйте их к себе (`scp root@<IP>:/opt/booknest/backups/<файл> .`).
- Эти же команды на локальной PostgreSQL проверены: `docs/lab12/backup-check.txt`.

## 7. Диагностика: «приложение недоступно»
Первые три команды:
1. `docker compose -f docker-compose.yml -f docker-compose.prod.yml ps` — какие сервисы не `Up`/`healthy`.
2. `docker compose -f docker-compose.yml -f docker-compose.prod.yml logs --tail=100 web api db` — причина падения (ошибка конфигурации Nginx, миграции, подключение к БД).
3. `curl -vI https://<домен>/health` — доходит ли запрос, какой статус, жив ли сертификат.

| Симптом | Вероятная причина → действие |
|---|---|
| сайт не открывается вообще | сервер/сеть: `ping <IP>`; `ufw status` (80/443 открыты?); `dig +short <домен>` (DNS верен?) |
| `web` перезапускается, в логах `cannot load certificate` | нет/просрочен сертификат → `bash deploy/init-letsencrypt.sh`; проверить `ls deploy/certbot/conf/live/` |
| браузер ругается на сертификат | срок истёк: `docker compose ... logs certbot`; `run --rm --entrypoint certbot certbot renew`; затем `docker compose ... exec web nginx -s reload` |
| 502 Bad Gateway | `api` не готов: `logs api` (миграции, `BOOKNEST_SECRET_KEY` короче 32, неверный пароль БД); `docker compose ... restart api` |
| `api` не стартует: `connection refused`/`password authentication failed` | `db` не healthy: `logs db`; пароль в `.env` изменили после первой инициализации тома — БД хранит старый пароль (см. `ALTER USER`) |
| ошибки 500 у пользователей | возьмите `request_id` из текста ошибки в интерфейсе: `docker compose ... logs api \| grep <request_id>` |
| не хватает места | `df -h`, `docker system df`; `docker image prune -f`; удалить старые копии из `backups/` |
| после перезагрузки сервера не поднялось | `systemctl status docker`; контейнеры с `restart: unless-stopped` поднимаются сами; иначе `... up -d` |
| 429 при входе | сработало ограничение попыток: подождать 5 минут (настраивается `BOOKNEST_LOGIN_*`) |

Журналы: у каждого контейнера ротация (3 файла по 10 МБ, драйвер `json-file`), `docker compose logs` читает их; системные — `journalctl -u docker`, `/var/log/auth.log` (попытки SSH, баны fail2ban: `fail2ban-client status sshd`).

## 8. Внешняя проверка и мониторинг
Эндпоинт `https://<домен>/health` (проверка процесса api) можно подключить к любому uptime-сервису (UptimeRobot и др.) с интервалом 5 минут.

## 9. Чек-лист безопасности сервера
- [ ] вход по паролю отключён, root только по ключу (`sshd -T`)
- [ ] ufw: только 22/80/443; `ss -tlnp` не показывает 5432 и 8000 на внешних адресах
- [ ] `.env` только на сервере, `chmod 600`, секрет уникален для сервера
- [ ] `git log -p -- .env*` в репозитории не содержит секретов (`bash backend/scripts/check_secrets.sh`)
- [ ] сертификат действителен, HTTP → HTTPS, есть HSTS
- [ ] политика `restart: unless-stopped`, ротация логов, ежедневный бэкап в cron
