# Отчёт по безопасности (ЛР 9)

Аудит собственного кода по 15 пунктам. Номера строк вычисляются скриптом `backend/scripts/build_security_review.py` (если фрагмент исчез из кода — сборка отчёта падает).
Колонка «Проверка» — тесты, подтверждающие поведение. Общий итог: `pytest` — 142 теста проходят, клиентские тесты — 38.

## 1. Хранение паролей
- **Угроза:** Пароли в открытом виде или быстрый хеш без соли.
- **Где в коде:** bcrypt через passlib: `backend/app/core/security.py:18`; сравнение — `backend/app/core/security.py:22`. Пароль ограничен 72 байтами (bcrypt обрезает хвост): `backend/app/schemas/auth.py:14`.
- **Проверка:** `test_security.py::test_hash_is_salted_and_not_plain`, `test_weak_passwords_rejected`
- **Статус:** выполнено

## 2. Хеш не покидает сервер
- **Угроза:** Утечка `password_hash` в ответе из-за отсутствия `response_model`.
- **Где в коде:** Схема `UserRead` не объявляет секретных полей: `backend/app/schemas/user.py:21`; у всех эндпоинтов `response_model`; в моделях хеш только в столбце: `backend/app/db/models.py:123`.
- **Проверка:** `test_contract.py::test_no_schema_declares_password_hash_or_secret_fields`, `test_every_endpoint_has_response_model_or_204`, `test_schemas.py::test_user_read_exposes_no_secrets`
- **Статус:** выполнено

## 3. Секрет подписи токенов
- **Угроза:** Ключ со значением по умолчанию в коде; короткий или «заглушечный» ключ.
- **Где в коде:** `SECRET_KEY` читается только из окружения, значения по умолчанию нет, длина ≥ 32: `backend/app/config.py:23`; заглушки отклоняются: `backend/app/core/settings_rules.py:11`. Без ключа приложение не стартует.
- **Проверка:** `test_contract.py::test_secrets_not_in_repo`, `test_authorization.py::test_placeholder_secrets_rejected`
- **Статус:** выполнено

## 4. Секреты в репозитории и истории
- **Угроза:** `.env` в Git; пароль к БД или ключ в исходниках.
- **Где в коде:** .env в .gitignore: `.gitignore:2`; в репозитории только `.env.example` с пустым ключом: `backend/.env.example:4`. Проверка истории и файлов: `backend/scripts/check_secrets.sh:6`.
- **Проверка:** `backend/scripts/check_secrets.sh` (вывод — в PR)
- **Статус:** выполнено

## 5. Алгоритм подписи JWT
- **Угроза:** Подмена алгоритма (`alg: none`), принятие любого алгоритма.
- **Где в коде:** Алгоритм зафиксирован `backend/app/core/security.py:12` и передаётся при разборе явным списком: `backend/app/core/security.py:47`.
- **Проверка:** `test_security.py::test_alg_none_token_rejected`, `test_wrong_secret_and_tampering_rejected`
- **Статус:** выполнено

## 6. Срок жизни и содержимое токена
- **Угроза:** Токен без срока; e-mail, телефон, имя в payload.
- **Где в коде:** Только `sub, role, exp, iat, type`: `backend/app/core/security.py:40`; обязательные поля при разборе: `backend/app/core/security.py:47`. Срок access 15–30 минут, refresh 1–7 дней проверяется конфигурацией: `backend/app/config.py:24`. Токен только подписан, не зашифрован: любой может прочитать payload (base64), поэтому чувствительных данных там нет.
- **Проверка:** `test_security.py::test_payload_has_only_allowed_claims`, `test_expired_token_rejected`, `test_token_without_required_claim_rejected`
- **Статус:** выполнено

## 7. Путаница типов токенов
- **Угроза:** Refresh-токен принимается как access (и наоборот).
- **Где в коде:** Поле `type` проверяется при разборе: `backend/app/core/security.py:51`. Права берутся из БД, а не из claim `role`: `backend/app/services/auth.py:77` — понижение роли и блокировка действуют сразу.
- **Проверка:** `test_security.py::test_refresh_is_not_an_access_token_and_vice_versa`, `test_auth_service.py::test_privileges_come_from_db_not_from_token`
- **Статус:** выполнено

## 8. Вход: единое сообщение и время ответа
- **Угроза:** Разные сообщения «нет пользователя» / «неверный пароль»; определение e-mail по времени ответа.
- **Где в коде:** Одно сообщение на любую неудачу: `backend/app/services/auth.py:18`; для несуществующего e-mail выполняется фиктивная проверка bcrypt: `backend/app/services/auth.py:48`. Отключённый аккаунт неотличим от неверного пароля.
- **Проверка:** `test_auth_service.py::test_every_failure_gives_the_same_message`, `test_unknown_email_still_spends_a_bcrypt_verification`
- **Статус:** выполнено; остаточный риск — см. «Принятые риски»

## 9. Перебор паролей
- **Угроза:** Неограниченное число попыток входа.
- **Где в коде:** Два ограничителя неудач: по паре IP+e-mail и по одному IP с большим порогом: `backend/app/services/auth.py:56`; ответ 429 с `Retry-After`: `backend/app/core/ratelimit.py:29`.
- **Проверка:** `test_auth_service.py::test_rate_limit_blocks_even_correct_password_then_expires`, `test_one_ip_cannot_guess_across_many_accounts`
- **Статус:** выполнено (в памяти процесса)

## 10. Авторизация по ролям на сервере
- **Угроза:** Защита только в интерфейсе: эндпоинты доступны напрямую.
- **Где в коде:** Три отдельные зависимости: `backend/app/core/deps.py:90` (401), `backend/app/core/deps.py:100` (403), `backend/app/core/deps.py:111` (владение). Все 6 изменяющих эндпоинтов каталога требуют librarian: `backend/app/routers/books.py:13`, `backend/app/routers/authors.py:14`; список пользователей — `backend/app/routers/users.py:20`. Матрица прав: `backend/app/core/permissions.py:10`.
- **Проверка:** `test_contract.py::test_every_catalog_write_endpoint_requires_librarian`, `test_matrix.py::test_matrix_matches_code`
- **Статус:** выполнено

## 11. IDOR: доступ к чужим объектам
- **Угроза:** Проверка только наличия токена без проверки владельца.
- **Где в коде:** Чужая выдача для member — 404, не 403 (существование не подтверждается): `backend/app/services/loans.py:53`; список для member сужается принудительно: `backend/app/services/loans.py:48`; member берёт книги только себе: `backend/app/services/loans.py:59`; чужой профиль — `backend/app/services/users.py:20`.
- **Проверка:** `test_authorization.py::test_idor_foreign_loan_is_404_for_get_and_return`, `test_foreign_and_missing_have_same_message`, `test_list_scope_member_cannot_widen_via_user_id`
- **Статус:** выполнено

## 12. Mass assignment и самоназначение роли
- **Угроза:** Клиент присылает `role: librarian` при регистрации.
- **Где в коде:** Схема регистрации не содержит поля роли: `backend/app/schemas/auth.py:24`; сервис всегда создаёт member: `backend/app/services/auth.py:41`. Librarian заводится только скриптом администратора: `backend/scripts/create_user.py:20`.
- **Проверка:** `test_schemas.py::test_register_valid_and_role_is_not_accepted`, `test_auth_service.py::test_register_forces_member_and_stores_only_hash`
- **Статус:** выполнено

## 13. CORS
- **Угроза:** `allow_origins=["*"]` вместе с `allow_credentials=True`.
- **Где в коде:** Явный список из настроек: `backend/app/core/cors.py:11`; credentials выключены (токен в заголовке, не в cookie): `backend/app/core/cors.py:2`; «*» и слэш в конце отвергает валидатор настроек: `backend/app/core/settings_rules.py:4`. Воспроизведение ошибки — в PR (чужой источник → 400 без заголовка, свой → разрешён).
- **Проверка:** `test_authorization.py::test_cors_foreign_origin_gets_no_allow_header`, `test_wildcard_and_sloppy_origins_rejected`
- **Статус:** выполнено

## 14. Токены на клиенте и XSS
- **Угроза:** Кража токена скриптом; отправка токена на сторонние сервисы.
- **Где в коде:** Токен добавляется в единственном месте: `client/src/api/client.ts:96`, и только на свой API: `client/src/api/client.ts:34` — запросы к Open Library токена не получают. Хранение: `client/src/shared/lib/session.ts:16` (localStorage — осознанный компромисс, обоснование в шапке файла); `dangerouslySetInnerHTML` запрещён линтером: `client/eslint.config.js:34`. Возврат после входа не принимает адреса вида `//host` (открытый редирект): `client/src/pages/LoginPage.tsx:11`.
- **Проверка:** `client.auth.test.ts` (7 тестов перехватчика), `session.test.ts`
- **Статус:** выполнено; риск XSS — см. «Принятые риски»

## 15. Утечки через ошибки, SQL и логи
- **Угроза:** Текст исключений и трассировки клиенту; SQL-инъекции; секреты в логах.
- **Где в коде:** 500 отдаёт общий текст, подробности только в лог: `backend/app/core/handlers.py:28`; все запросы к БД — через ORM с параметрами, поиск `LIKE` экранирован: `backend/app/repositories/books.py:22`; middleware логирует путь без строки запроса и без тела (токены и пароли не попадают в лог): `backend/app/core/logging.py:34`; для 401 отдаётся `WWW-Authenticate`: `backend/app/core/handlers.py:20`.
- **Проверка:** `test_contract.py::test_layers_sql_only_in_repositories`, `test_contract.py::test_no_create_all_and_no_module_level_session`
- **Статус:** выполнено

## Найденные при аудите дефекты и их исправление

- **Перебор аккаунтов с одного IP обходил лимит.** Первая версия ограничителя считала неудачи только по паре «IP + e-mail»: подставляя новые e-mail, один адрес мог пробовать пароли без остановки. *Исправлено:* добавлен второй ограничитель по IP (порог 20 за окно), тест `test_one_ip_cannot_guess_across_many_accounts`.
- **Открытый редирект после входа в клиенте (код ЛР 6).** Проверка `from.startsWith('/')` пропускала адреса вида `//evil.example`. Значение приходит из состояния роутера, а не из URL, поэтому эксплуатация затруднена, но защита должна быть строгой. *Исправлено:* добавлено условие `!startsWith('//')` в `LoginPage.returnTo`.
- **Токен мог уйти на сторонний сервис.** Если бы заголовок Authorization добавлялся ко всем запросам клиента, он попадал бы и на Open Library. *Исправлено:* токен добавляется только когда `base === LIBRARY_API`; тесты `токен НЕ уходит на сторонний API`.
- **Заблокированные аккаунты после миграции.** Существующие читатели не имеют пароля; пустой или предсказуемый хеш позволил бы войти. *Исправлено:* миграция `0003` ставит хеш `'!'`, который `verify_password` никогда не принимает; проверено на PostgreSQL и тестом `test_unusable_hash_never_verifies`.

## Принятые риски (не исправлялись)

- **Refresh-токен нельзя отозвать до истечения (до 7 дней)**: выход из системы только стирает токены на клиенте. Смягчение: блокировка пользователя (`is_active=false`) и смена роли действуют сразу (проверка по БД при каждом запросе и при обновлении). Исправление — denylist (дополнительное задание, не делалось).
- **Токены в localStorage доступны скрипту при XSS.** Альтернатива — HttpOnly-cookie для refresh-токена (дополнительное задание, не делалось): защищает от кражи скриптом, но требует защиты от CSRF и `allow_credentials=True`. Смягчение сейчас: нет `dangerouslySetInnerHTML`, короткий access, токен только на свой API.
- **Ограничитель попыток живёт в памяти процесса**: при нескольких воркерах лимит действует на каждого отдельно, после перезапуска сбрасывается. Для продакшена — Redis или шлюз.
- **Регистрация подтверждает существование e-mail (409).** Это неизбежно для сценария «занят e-mail» из задания; вход при этом не раскрывает ничего.
- **Заблокированный аккаунт (`'!'`) проверяется быстрее обычного**: по времени ответа теоретически отличим от неверного пароля. Риск низкий: такие записи — только перенесённые из старой схемы.
- **Swagger UI открыт** (`/docs`); в продакшене его отключают или закрывают. **HTTPS и HSTS** — задача развёртывания, в код не входят. При `BOOKNEST_SQL_ECHO=true` параметры запросов (включая хеш при регистрации) попадают в лог — флаг только для отладки.
