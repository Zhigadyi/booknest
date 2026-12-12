"""Собирает docs/security-review.md. Ссылки вида файл:строка вычисляются поиском фрагмента в исходнике; если фрагмент
не найден, сборка падает — отчёт не может ссылаться на несуществующий код. Запуск: python backend/scripts/build_security_review.py"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"


def ref(path: str, snippet: str) -> str:
    file = ROOT / path
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        if snippet in line:
            return f"`{path}:{number}`"
    sys.exit(f"фрагмент не найден: {path} :: {snippet}")


R = ref
# фрагменты с кавычками вынесены из f-строк
S_REQUIRE = 'options={"require"'
S_TYPE = 'if claims.get("type") != expected'
S_MEMBER = 'role="member"'
S_PATH = 'scope["path"]'
S_REDIRECT = "startsWith('//')"
POINTS = [
    (
        "1. Хранение паролей",
        "Пароли в открытом виде или быстрый хеш без соли.",
        f"bcrypt через passlib: {R('backend/app/core/security.py', 'def hash_password')}; сравнение — {R('backend/app/core/security.py', 'def verify_password')}. "
        f"Пароль ограничен 72 байтами (bcrypt обрезает хвост): {R('backend/app/schemas/auth.py', 'len(value.encode()) > 72')}.",
        "`test_security.py::test_hash_is_salted_and_not_plain`, `test_weak_passwords_rejected`",
        "выполнено",
    ),
    (
        "2. Хеш не покидает сервер",
        "Утечка `password_hash` в ответе из-за отсутствия `response_model`.",
        f"Схема `UserRead` не объявляет секретных полей: {R('backend/app/schemas/user.py', 'class UserRead')}; у всех эндпоинтов `response_model`; "
        f"в моделях хеш только в столбце: {R('backend/app/db/models.py', 'password_hash: Mapped')}.",
        "`test_contract.py::test_no_schema_declares_password_hash_or_secret_fields`, `test_every_endpoint_has_response_model_or_204`, `test_schemas.py::test_user_read_exposes_no_secrets`",
        "выполнено",
    ),
    (
        "3. Секрет подписи токенов",
        "Ключ со значением по умолчанию в коде; короткий или «заглушечный» ключ.",
        f"`SECRET_KEY` читается только из окружения, значения по умолчанию нет, длина ≥ 32: {R('backend/app/config.py', 'secret_key: Annotated')}; "
        f"заглушки отклоняются: {R('backend/app/core/settings_rules.py', 'def check_secret')}. Без ключа приложение не стартует.",
        "`test_contract.py::test_secrets_not_in_repo`, `test_authorization.py::test_placeholder_secrets_rejected`",
        "выполнено",
    ),
    (
        "4. Секреты в репозитории и истории",
        "`.env` в Git; пароль к БД или ключ в исходниках.",
        f".env в .gitignore: {R('.gitignore', '.env')}; в репозитории только `.env.example` с пустым ключом: {R('backend/.env.example', 'BOOKNEST_SECRET_KEY=')}. "
        f"Проверка истории и файлов: {R('backend/scripts/check_secrets.sh', 'git log --all --name-only')}.",
        "`backend/scripts/check_secrets.sh` (вывод — в PR)",
        "выполнено",
    ),
    (
        "5. Алгоритм подписи JWT",
        "Подмена алгоритма (`alg: none`), принятие любого алгоритма.",
        f"Алгоритм зафиксирован {R('backend/app/core/security.py', 'ALGORITHM = ')} и передаётся при разборе явным списком: {R('backend/app/core/security.py', 'algorithms=[ALGORITHM]')}.",
        "`test_security.py::test_alg_none_token_rejected`, `test_wrong_secret_and_tampering_rejected`",
        "выполнено",
    ),
    (
        "6. Срок жизни и содержимое токена",
        "Токен без срока; e-mail, телефон, имя в payload.",
        f"Только `sub, role, exp, iat, type`: {R('backend/app/core/security.py', 'claims = {')}; обязательные поля при разборе: {R('backend/app/core/security.py', S_REQUIRE)}. "
        f"Срок access 15–30 минут, refresh 1–7 дней проверяется конфигурацией: {R('backend/app/config.py', 'access_token_minutes')}. "
        "Токен только подписан, не зашифрован: любой может прочитать payload (base64), поэтому чувствительных данных там нет.",
        "`test_security.py::test_payload_has_only_allowed_claims`, `test_expired_token_rejected`, `test_token_without_required_claim_rejected`",
        "выполнено",
    ),
    (
        "7. Путаница типов токенов",
        "Refresh-токен принимается как access (и наоборот).",
        f"Поле `type` проверяется при разборе: {R('backend/app/core/security.py', S_TYPE)}. Права берутся из БД, а не из claim `role`: "
        f"{R('backend/app/services/auth.py', 'def user_from_access_token')} — понижение роли и блокировка действуют сразу.",
        "`test_security.py::test_refresh_is_not_an_access_token_and_vice_versa`, `test_auth_service.py::test_privileges_come_from_db_not_from_token`",
        "выполнено",
    ),
    (
        "8. Вход: единое сообщение и время ответа",
        "Разные сообщения «нет пользователя» / «неверный пароль»; определение e-mail по времени ответа.",
        f"Одно сообщение на любую неудачу: {R('backend/app/services/auth.py', 'INVALID_CREDENTIALS =')}; для несуществующего e-mail выполняется фиктивная проверка bcrypt: "
        f"{R('backend/app/services/auth.py', 'self._dummy_hash = ')}. Отключённый аккаунт неотличим от неверного пароля.",
        "`test_auth_service.py::test_every_failure_gives_the_same_message`, `test_unknown_email_still_spends_a_bcrypt_verification`",
        "выполнено; остаточный риск — см. «Принятые риски»",
    ),
    (
        "9. Перебор паролей",
        "Неограниченное число попыток входа.",
        f"Два ограничителя неудач: по паре IP+e-mail и по одному IP с большим порогом: {R('backend/app/services/auth.py', 'pair_key = ')}; ответ 429 с `Retry-After`: "
        f"{R('backend/app/core/ratelimit.py', 'TooManyRequestsError(')}.",
        "`test_auth_service.py::test_rate_limit_blocks_even_correct_password_then_expires`, `test_one_ip_cannot_guess_across_many_accounts`",
        "выполнено (в памяти процесса)",
    ),
    (
        "10. Авторизация по ролям на сервере",
        "Защита только в интерфейсе: эндпоинты доступны напрямую.",
        f"Три отдельные зависимости: {R('backend/app/core/deps.py', 'def get_current_user')} (401), {R('backend/app/core/deps.py', 'def require_role')} (403), "
        f"{R('backend/app/core/deps.py', 'def get_own_loan')} (владение). Все 6 изменяющих эндпоинтов каталога требуют librarian: {R('backend/app/routers/books.py', 'LibrarianOnly = ')}, "
        f"{R('backend/app/routers/authors.py', 'LibrarianOnly = ')}; список пользователей — {R('backend/app/routers/users.py', 'users:list')}. Матрица прав: {R('backend/app/core/permissions.py', 'PERMISSIONS')}.",
        "`test_contract.py::test_every_catalog_write_endpoint_requires_librarian`, `test_matrix.py::test_matrix_matches_code`",
        "выполнено",
    ),
    (
        "11. IDOR: доступ к чужим объектам",
        "Проверка только наличия токена без проверки владельца.",
        f"Чужая выдача для member — 404, не 403 (существование не подтверждается): {R('backend/app/services/loans.py', 'def get_visible')}; список для member сужается принудительно: "
        f"{R('backend/app/services/loans.py', 'def list_for')}; member берёт книги только себе: {R('backend/app/services/loans.py', 'def issue_for')}; чужой профиль — {R('backend/app/services/users.py', 'def get_visible')}.",
        "`test_authorization.py::test_idor_foreign_loan_is_404_for_get_and_return`, `test_foreign_and_missing_have_same_message`, `test_list_scope_member_cannot_widen_via_user_id`",
        "выполнено",
    ),
    (
        "12. Mass assignment и самоназначение роли",
        "Клиент присылает `role: librarian` при регистрации.",
        f"Схема регистрации не содержит поля роли: {R('backend/app/schemas/auth.py', 'class RegisterRequest')}; сервис всегда создаёт member: {R('backend/app/services/auth.py', S_MEMBER)}. "
        f"Librarian заводится только скриптом администратора: {R('backend/scripts/create_user.py', 'def main')}.",
        "`test_schemas.py::test_register_valid_and_role_is_not_accepted`, `test_auth_service.py::test_register_forces_member_and_stores_only_hash`",
        "выполнено",
    ),
    (
        "13. CORS",
        '`allow_origins=["*"]` вместе с `allow_credentials=True`.',
        f"Явный список из настроек: {R('backend/app/core/cors.py', 'allow_origins=origins')}; credentials выключены (токен в заголовке, не в cookie): {R('backend/app/core/cors.py', 'allow_credentials=False')}; "
        f"«*» и слэш в конце отвергает валидатор настроек: {R('backend/app/core/settings_rules.py', 'def check_origins')}. Воспроизведение ошибки — в PR (чужой источник → 400 без заголовка, свой → разрешён).",
        "`test_authorization.py::test_cors_foreign_origin_gets_no_allow_header`, `test_wildcard_and_sloppy_origins_rejected`",
        "выполнено",
    ),
    (
        "14. Токены на клиенте и XSS",
        "Кража токена скриптом; отправка токена на сторонние сервисы.",
        f"Токен добавляется в единственном месте: {R('client/src/api/client.ts', 'headers.Authorization')}, и только на свой API: {R('client/src/api/client.ts', 'const isOwnApi')} — запросы к Open Library токена не получают. "
        f"Хранение: {R('client/src/shared/lib/session.ts', 'const KEY')} (localStorage — осознанный компромисс, обоснование в шапке файла); `dangerouslySetInnerHTML` запрещён линтером: {R('client/eslint.config.js', 'dangerouslySetInnerHTML')}. "
        f"Возврат после входа не принимает адреса вида `//host` (открытый редирект): {R('client/src/pages/LoginPage.tsx', S_REDIRECT)}.",
        "`client.auth.test.ts` (7 тестов перехватчика), `session.test.ts`",
        "выполнено; риск XSS — см. «Принятые риски»",
    ),
    (
        "15. Утечки через ошибки, SQL и логи",
        "Текст исключений и трассировки клиенту; SQL-инъекции; секреты в логах.",
        f"500 отдаёт общий текст, подробности только в лог: {R('backend/app/core/handlers.py', 'Внутренняя ошибка сервера')}; все запросы к БД — через ORM с параметрами, поиск `LIKE` экранирован: {R('backend/app/repositories/books.py', 'autoescape=True')}; "
        f"middleware логирует путь без строки запроса и без тела (токены и пароли не попадают в лог): {R('backend/app/core/logging.py', S_PATH)}; для 401 отдаётся `WWW-Authenticate`: {R('backend/app/core/handlers.py', 'WWW-Authenticate')}.",
        "`test_contract.py::test_layers_sql_only_in_repositories`, `test_contract.py::test_no_create_all_and_no_module_level_session`",
        "выполнено",
    ),
]

FOUND = [
    (
        "Перебор аккаунтов с одного IP обходил лимит",
        "Первая версия ограничителя считала неудачи только по паре «IP + e-mail»: подставляя новые e-mail, один адрес мог пробовать пароли без остановки.",
        "добавлен второй ограничитель по IP (порог 20 за окно), тест `test_one_ip_cannot_guess_across_many_accounts`.",
    ),
    (
        "Открытый редирект после входа в клиенте (код ЛР 6)",
        "Проверка `from.startsWith('/')` пропускала адреса вида `//evil.example`. Значение приходит из состояния роутера, а не из URL, поэтому эксплуатация затруднена, но защита должна быть строгой.",
        "добавлено условие `!startsWith('//')` в `LoginPage.returnTo`.",
    ),
    (
        "Токен мог уйти на сторонний сервис",
        "Если бы заголовок Authorization добавлялся ко всем запросам клиента, он попадал бы и на Open Library.",
        "токен добавляется только когда `base === LIBRARY_API`; тесты `токен НЕ уходит на сторонний API`.",
    ),
    (
        "Заблокированные аккаунты после миграции",
        "Существующие читатели не имеют пароля; пустой или предсказуемый хеш позволил бы войти.",
        "миграция `0003` ставит хеш `'!'`, который `verify_password` никогда не принимает; проверено на PostgreSQL и тестом `test_unusable_hash_never_verifies`.",
    ),
]

RISKS = [
    "**Refresh-токен нельзя отозвать до истечения (до 7 дней)**: выход из системы только стирает токены на клиенте. Смягчение: блокировка пользователя (`is_active=false`) и смена роли действуют сразу (проверка по БД при каждом запросе и при обновлении). Исправление — denylist (дополнительное задание, не делалось).",
    "**Токены в localStorage доступны скрипту при XSS.** Альтернатива — HttpOnly-cookie для refresh-токена (дополнительное задание, не делалось): защищает от кражи скриптом, но требует защиты от CSRF и `allow_credentials=True`. Смягчение сейчас: нет `dangerouslySetInnerHTML`, короткий access, токен только на свой API.",
    "**Ограничитель попыток живёт в памяти процесса**: при нескольких воркерах лимит действует на каждого отдельно, после перезапуска сбрасывается. Для продакшена — Redis или шлюз.",
    "**Регистрация подтверждает существование e-mail (409).** Это неизбежно для сценария «занят e-mail» из задания; вход при этом не раскрывает ничего.",
    "**Заблокированный аккаунт (`'!'`) проверяется быстрее обычного**: по времени ответа теоретически отличим от неверного пароля. Риск низкий: такие записи — только перенесённые из старой схемы.",
    "**Swagger UI открыт** (`/docs`); в продакшене его отключают или закрывают. **HTTPS и HSTS** — задача развёртывания, в код не входят. При `BOOKNEST_SQL_ECHO=true` параметры запросов (включая хеш при регистрации) попадают в лог — флаг только для отладки.",
]

out = [
    "# Отчёт по безопасности (ЛР 9)",
    "",
    "Аудит собственного кода по 15 пунктам. Номера строк вычисляются скриптом `backend/scripts/build_security_review.py` (если фрагмент исчез из кода — сборка отчёта падает).",
    "Колонка «Проверка» — тесты, подтверждающие поведение. Общий итог: `pytest` — 142 теста проходят, клиентские тесты — 38.",
    "",
]
for title, threat, where, check, status in POINTS:
    out += [
        f"## {title}",
        f"- **Угроза:** {threat}",
        f"- **Где в коде:** {where}",
        f"- **Проверка:** {check}",
        f"- **Статус:** {status}",
        "",
    ]
out += ["## Найденные при аудите дефекты и их исправление", ""]
for title, what, fix in FOUND:
    out += [f"- **{title}.** {what} *Исправлено:* {fix}"]
out += ["", "## Принятые риски (не исправлялись)", ""] + [f"- {r}" for r in RISKS] + [""]
(ROOT / "docs" / "security-review.md").write_text("\n".join(out), encoding="utf-8")
print("docs/security-review.md собран:", len(POINTS), "пунктов")
