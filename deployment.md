# Telemax 3.5.14 — установка и обновление

Комплект: `telemax.py`, `telemax_test.py`, этот `deployment.md`. Python 3.10+,
Linux, `curl`, **maxapi-python==2.5.1**. Зависимости при запуске не устанавливаются.
Версия приложения **3.5.14**, формат БД **351** — разные номера: формат не меняется
просто из-за нового номера релиза.

## Обновление 3.5.14

Для видео из MAX в Telegram, включая зеркала, мост проверяет MP4 по убыванию
качества. Если готового варианта подходящего размера нет, используются
системные ffmpeg и ffprobe. Нужен H.264 NVENC или libx264 и кодировщик AAC.
Проверка в окружении службы — `python -m unittest telemax_test.VideoTests`.
Сжатие выполняется по одному ролику. Временный исходник ограничен 512 МиБ,
учитываются общий бюджет очереди и резерв места. Результат сжатия ограничен
47 000 000 байт и настройкой MAX_MEDIA_MB. Проверяются размер, длительность
и наличие звука. Прочие вложения и направление из Telegram не меняются.

Кэш использует аккаунт, ID видео и лимит выдачи. Готовый файл переиспользуется
между пересылками и удаляется обычной очисткой после 24 часов, если на него
нет активных ссылок. Каждое сообщение сохраняет собственный маршрут.
Старые dead автоматически не отправляются. Перед ручным повтором сверяйте ID
видео, чат и тему. Для одной доставки выбирайте одно задание без текста.

## Обновление 3.5.13

Для пересланных FILE и VIDEO без исходного чата или ID сообщения мост использует пару идентификаторов полученного сообщения. Старые задания to_tg можно повторить по номеру. Автоматического повтора dead нет.

## Обновление 3.5.12

- PyMax 2.5.1 и pip 26.3.1 с проверкой SHA-256. PySocks 1.7.1, сборка через
  WAN3, маршруты приложений, сертификаты и схема 351 сохранены.
- `deploy.sh` (включая `--dry-run`) проверяет локальную сессию до остановки.
  `--check-session` открывает SQLite только для чтения. Действительность токена
  подтверждает только MAX при подключении. Перенос или сброс сессии не нужен.
- Служба без терминала не инициирует SMS и не сбрасывает отклонённый токен.
  При отзыве сессии остановите службу, запустите `cd ~/telemax && ./venv/bin/python telemax.py`
  в интерактивном терминале от htpc и завершите вход. После подключения прервите
  ручной процесс Ctrl+C и выполните `sudo systemctl start telemax.service`.
  Не удаляйте каталог сессии и не запускайте `--init` для обновления.
- При отказе MAX с `FAIL_LOGIN_TOKEN` или `FAIL_LOGOUT_ALL` установщик
  оставляет новую версию остановленной и выводит `MAX LOGIN REQUIRED`.
  Старая версия могла бы автоматически сбросить токен при откате.
  После успешного входа Telemax сам удалит файл `.max-login-required`.
  Другие ошибки запуска по-прежнему вызывают откат кода и окружения.

### Обновление обоих мостов с телефона

Для этой пары выпусков можно запустить в SSH под пользователем htpc

```bash
tmux new -s bridges 'cd ~/distros/telemax && git pull --ff-only origin main && bash update-bridges.sh; exec bash'
```

При обрыве связи вернитесь командой `tmux attach -t bridges`. Введите пароль
sudo в терминале, если он потребуется. После завершения закройте сеанс через `exit`.

Сценарий ожидает активные службы, checkout TeleVK в `~/televk/source` и
установленную TeleVK 0.1.6 или 0.1.7. Проверяет GitHub Actions для обоих
коммитов и обновляет сначала Telemax, затем TeleVK. При первой ошибке
останавливается. У каждой службы свои резервные копии и откат.
Если второй этап не прошёл, успешное обновление Telemax сохраняется.
Штатный `deploy.sh` по-прежнему обновляет только Telemax.

## Исправления 3.5.11

- Сборка зависимостей отделена от установки. На HTPC официальный PyPI
  и files.pythonhosted.org доступны сборщику только через настроенный локальный
  socks5h (WAN3, по умолчанию 127.0.0.1:11080). Параметр TELEMAX_PIP_PROXY
  допускает другой локальный порт, только если он также ведёт в WAN3.
- Изоляция окружения pip/curl: конфиги pip, NO_PROXY, внешние CA и зеркала
  не наследуются. Для скачивания pip дополнительно ограничен Python audit hook:
  разрешено подключение только к локальному прокси; внешний локальный DNS
  блокируется. Это защита на уровне приложения, не системный firewall.
- Скачиваются только wheels; сборка sdist и сетевые обращения во время
  установки не требуются. При отсутствии совместимого wheel или сбое WAN3
  сборка прерывается до остановки рабочего сервиса.
- Зафиксированы pip 26.3, PySocks 1.7.1 и maxapi-python 2.5.0 с проверенными
  SHA-256 wheels. Транзитивные пакеты разрешаются заново, затем pip check,
  регрессионные тесты и проверка конфигурации. Это не полный dependency lock.
- В новом venv остаются requirements.installed.txt и wheels.sha256; временный
  wheelhouse удаляется. Для аудита без установки:
  `~/telemax/venv/bin/python -I ~/distros/telemax/build_deps.py audit`.
- Штатный deploy.sh и rollback сохранены; формат БД 351, конфиг, TLS MAX,
  MAX/WAN1, Telegram/WAN3 и системные сертификаты не изменены. CA MAX не
  участвует в скачивании Python-пакетов. GitHub Actions работает в своей
  сети, без доступа к домашнему WAN3.

## Исправления 3.5.10

- Область применения локального Russian Trusted Root CA расширена с одного
  `fd2.oneme.ru` на DNS-поддомены `*.oneme.ru` (включая вложенные поддомены).
  Сам `oneme.ru`, похожие имена и домены с посторонним DNS-суффиксом исключены.
- Системное доверие проверяется первым на каждом HTTPS-переходе; только при
  curl 60 прямое скачивание MAX-вложения может однократно повториться с
  локальным CA, отпечаток которого по-прежнему проверяется. Проверки TLS,
  имени сервера, публичного IP, редиректов и лимитов не отключаются.
  Неудачные частичные файлы и заголовки удаляются до повтора.
- Это изменение только загрузчика MAX-вложений. Telegram, PyMax, внешние
  запросы, прокси и системное хранилище CA не меняются. Риск доверия
  дополнительному УЦ теперь ограничен всем пространством поддоменов MAX,
  а не одним CDN-хостом.
- Уже установленный `~/telemax/certs/max-file-root-ca.pem` сохраняется,
  переустанавливать сертификат не нужно. Формат БД 351, конфигурация
  и очередь не меняются; deploy.sh обновляет приложение после успешного CI.
  При отсутствии PEM сохраняется только штатная проверка TLS.

## Исправления 3.5.9 (история; область CA обновлена в 3.5.10)

- Для файлового CDN MAX `fd2.oneme.ru`, использующего Russian Trusted Root CA,
  добавлено явное локальное доверие: если оператор разместил ровно один PEM
  корневого сертификата в `~/telemax/certs/max-file-root-ca.pem` (в runtime root),
  Telemax проверяет закреплённый SHA-256 DER и передаёт этот файл в curl как
  `--cacert` исключительно для указанного хоста. В отсутствие файла остаётся
  обычная системная проверка TLS. Ошибочный файл не используется.
- Каждый редирект заново проходит существующую проверку публичного DNS/IP,
  специальный CA не переносится на другие хосты, Telegram и PyMax не затронуты.
  `--insecure` не применяется; системное хранилище не изменяется.
- Ошибка curl 60 теперь содержит безопасные сведения о хосте и закреплённом IP
  без URL, токенов и stderr. Число попыток и защита от дублей не изменены.
- `/retry_dlq ID` сообщает фактическое состояние задачи и время следующей
  попытки для pending. Force предлагается только для uncertain.
- Схема 351, конфигурация, маршруты, прокси и SDK не меняются.

### Локальный корневой сертификат (только при необходимости)

Получите RSA PEM Russian Trusted Root CA с официальной страницы
https://www.gosuslugi.ru/crt (прямой адрес:
https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt).
Не отключайте TLS при скачивании. Перед установкой проверьте SHA-256
DER сертификата командой `openssl x509 -in FILE -outform DER | sha256sum`:
`d26d2d0231b7c39f92cc738512ba54103519e4405d68b5bd703e9788ca8ecf31`.
При несовпадении не устанавливайте файл. Сохраните один сертификат в формате
PEM по указанному выше пути, с правами 0600; системный CA bundle не изменяйте.
Проверка: `curl -q -4 --noproxy '*' --cacert "$HOME/telemax/certs/max-file-root-ca.pem" -I https://fd2.oneme.ru/`.
HTTP 403/404 после успешного TLS допустим для корня домена.

После зелёного CI обновите через штатный deploy.sh. Сначала повторите одну
конкретную задачу dead через /retry_dlq ID и проверьте доставку. Если задача
pending, она сама повторится. Удаление локального PEM возвращает обычную проверку
TLS; при ротации сертификата требуется отдельная проверка нового отпечатка и обновление.

## Исправления 3.5.8

- Исправлен цикл проверки обновлений PyMax. При ошибке сети планировщик
  использует `attempted_at` последней неудачной проверки, даже если в
  `pymax_update_state` остался старый `checked_at` успешной проверки.
- Неудачные проверки повторяются не чаще одного раза в час (с учётом
  `PYMAX_UPDATE_CHECK_HOURS`); при успехе снова действует обычный период
  проверки (по умолчанию 24 часа). Ошибки больше не порождают сотни
  запросов и записей SQLite за секунду.
- Добавлены unit-тесты расчёта задержки и асинхронного планировщика,
  в том числе сценарий: старая успешная проверка → недоступный WAN3.
- Формат БД **351**, `constants.json`, очередь, MAX-сессия,
  настройки SOCKS5 и закреплённая PyMax **2.5.0** не меняются.
  Миграция и ручная очистка SQLite не нужны.

Обновление после успешного GitHub Actions: `cd ~/distros/telemax &&
git pull --ff-only origin main && ./deploy.sh --dry-run && ./deploy.sh`.
`deploy.sh` создаёт резервную копию перед заменой production.

## Исправления 3.5.7

- В PyMax 2.5.0 native `forward_message()` сериализует `link.messageId`
  как строку, а MAX возвращает `proto.payload: Expected number`. Telemax
  корректирует только поле `messageId` перед отправкой. Нативный forward
  сохраняется, повторной загрузки фото/файлов нет.
- Явный ответ сервера `proto.payload` переводится в `dead` (отказ валидации),
  а не `uncertain`; прочие неопределённые сетевые отправки сохраняют защиту
  от автоматических дублей.
- Повторное пересланное сообщение внутри той же MAX-группы подавляется
  только если оригинал с тем же source chat/message ID уже обработан.
  Форварды из других MAX-групп не подавляются.
- Добавлены соответствующие unit/SDK-контрактные тесты; формат SQLite **351**,
  `constants.json`, MAX-сессии и маршруты зеркалирования не меняются.

После подтверждения коммита дождитесь успешного GitHub Actions, затем выполните
`cd ~/distros/telemax && git pull --ff-only origin main && ./deploy.sh`.
Старые `uncertain` задачи (#898, #902) автоматически не воспроизводятся.
Новый forward сначала протестируйте на новом сообщении.

## Рекомендуемое обновление из Git

Репозиторий клонируется в `/home/htpc/distros/telemax`, рабочая папка
остаётся `/home/htpc/telemax`. Для повторных обновлений:

```bash
cd ~/distros/telemax
git pull --ff-only origin main
./deploy.sh --dry-run
./deploy.sh
```

Скрипт отказывается обновлять production при красном GitHub Actions, собирает
изолированный venv с версией SDK из исходников, запускает тесты и проверяет конфиг,
делает backup SQLite и прежнего venv, затем переключает код и запускает systemd.
`constants.json`, `session_cache` и сама рабочая БД не копируются поверх.

## Быстрое обновление с 3.5.5 (историческая инструкция)

Для текущего релиза используйте deploy.sh: ниже сохранён старый сценарий,
не предназначенный для повторного применения на HTPC.

Формат БД в 3.5.6 остаётся **351**, поэтому для уже работающей 3.5.5 миграция не нужна.
Остановите сервис, сделайте backup `telemax.py` и SQLite, замените `telemax.py` и
`telemax_test.py`, выполните `--check`/тесты и запустите сервис. `constants.json`
можно оставить без изменений: новый `MIRROR_RULES` необязателен и по умолчанию пуст.

```bash
cd /home/htpc/telemax
sudo systemctl stop telemax.service
cp -p telemax.py "telemax.py.pre-3.5.6.$(date +%Y%m%d-%H%M%S)"
sqlite3 telegram_queue.db ".backup 'telegram_queue.db.pre-3.5.6.bak'"
./venv/bin/python -m pip freeze > requirements.pre-3.5.6.txt
./venv/bin/python -m pip install --proxy socks5h://127.0.0.1:11080 "maxapi-python==2.5.0"
./venv/bin/python -m pip check
cp /path/to/release/telemax.py /path/to/release/telemax_test.py .
./venv/bin/python telemax.py --check
./venv/bin/python -m unittest -v telemax_test
sudo systemctl start telemax.service
sudo journalctl -u telemax.service -n 80 --no-pager
```

Существующая MAX-сессия, топики, mute, очередь и DLQ сохраняются. Старые command-ошибки,
уже попавшие в DLQ до обновления, автоматически не удаляются. Их можно отменить после
проверки новой версии.

## Обновление более старой установки: БД не удалять

Эта инструкция **заменяет прежний совет создать пустую БД и перенести только
`tm_routes`**. Сохраняются задачи и их ID, результаты отправок, смещения Telegram,
привязки существующих топиков, mute-политики, старые алиасы, файлы и сессия MAX.

Поддерживаются:

- Однофайловая **3.0.0** с `tm_meta.schema=3` и таблицами `tm_jobs`/`tm_routes`.
- **3.5.0 и 3.5.1** с `tm_meta.schema=350`.
- Уже обновлённый формат `351`: повторная команда ничего не переносит заново.

Другая ранее выданная реализация 3.0 с таблицей `bridge_jobs`, а также исходная
версия только с `queue_v2`, **не поддерживаются этой командой**. Она откажется
менять такие БД. Не исправляйте номер schema вручную.

`--upgrade-db` — встроенная офлайн-команда приложения, **не отдельный скрипт**.
Она проверяет структуру и привязку к Telegram, создаёт проверенную SQLite-копию
в `backups/pre-3.5.6-<время>-<суффикс>/`, затем одной транзакцией добавляет
`tm_seen`, индекс срока хранения и поле `tm_jobs.retry_since`. Старые задачи,
маршруты и смещение не переписываются. Архивные `queue_v2`, `queue_dead_letter`
и другие старые таблицы остаются на месте, **но никогда не импортируются снова**.

Для старого schema 3 нужен `--confirm-legacy-bot`: раньше ID бота не сохранялся
в БД. Этот флаг означает, что вы проверили: в конфигурации **тот же бот**, для
которого было сохранено смещение Telegram. Для schema 350/351 флаг не ослабляет
проверку записанного ID. `TG_CHAT_ID` и аккаунт MAX также нельзя подменять.

### Порядок действий

Распакуйте ZIP в `/home/htpc/telemax/update_3.5.6`, **не поверх работающих файлов**.
Все команды Python, тесты и операции с рабочими файлами выполняйте от `htpc`.
Используйте Bash. Если каталог или имя сервиса другие, замените их согласованно.

```bash
# Выполняйте блок по шагам; намеренно без `set -e`, чтобы ошибка команды
# не закрыла интерактивную SSH-сессию.
cd /home/htpc/telemax
RELEASE="$PWD/update_3.5.6"
SERVICE=telemax.service

# Проверки нового кода до остановки старого сервиса. Нет входа в MAX/Telegram.
./venv/bin/python "$RELEASE/telemax.py" --version
./venv/bin/python "$RELEASE/telemax.py" --config "$PWD/constants.json" --check-config
(cd "$RELEASE" && ../venv/bin/python -m unittest -v telemax_test)
command -v sqlite3 >/dev/null

sudo systemctl stop "$SERVICE"
# Остановите и вручную запущенные экземпляры. Они используют тот же bot token.

umask 077
SNAP="$PWD/backups/manual-pre-3.5.6-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -m 700 -p "$SNAP"
sqlite3 telegram_queue.db ".backup '$SNAP/telegram_queue.db'"
test "$(sqlite3 "$SNAP/telegram_queue.db" 'PRAGMA quick_check;')" = ok
items=(telemax.py constants.json session_cache media_queue)
if test -d inbox; then items+=(inbox); fi
if test -d dumps; then items+=(dumps); fi
tar -czf "$SNAP/runtime-files.tar.gz" -- "${items[@]}"
./venv/bin/python -m pip freeze > "$SNAP/requirements.installed.txt"
sudo systemctl cat "$SERVICE" > "$SNAP/systemd-unit.txt"
printf 'Полный снимок: %s\n' "$SNAP"

# Подтверждение флагом допустимо только при сохранении того же бота.
./venv/bin/python "$RELEASE/telemax.py" --config "$PWD/constants.json" \
    --upgrade-db --confirm-legacy-bot

cp "$RELEASE/telemax.py" "$RELEASE/telemax_test.py" "$RELEASE/deployment.md" .
./venv/bin/python telemax.py --check

sudo systemctl start "$SERVICE"
sudo systemctl status "$SERVICE" --no-pager
sudo journalctl -u "$SERVICE" -n 80 --no-pager
```

Если шаг не прошёл, **не запускайте новый сервис вопреки ошибке**. Не выполняйте
`--init`, не удаляйте `-wal`/`-shm` и не переносите вручную только топики. Новая
версия продолжает использовать тот же `session_cache`; действующая сессия не
требует нового SMS-входа. Отозванная сервером сессия — отдельный случай.

Необязательные новые настройки имеют значения по умолчанию. Для перехода не нужно
переписывать действующий `constants.json` или обновлять рабочий venv.
`--check-config` выявит ошибочные/лишние ключи до остановки сервиса.

### После запуска

Проверьте `/status`, текст в обе стороны, файл и сообщение со ссылкой. Убедитесь,
что сообщения приходят в существующие темы, а `/mute`, `/unmute` и `/chat` работают.
Существующие `dead`/`uncertain` задачи не воспроизводятся автоматически.
Для старого `Unsupported MAX attachment type: CONTROL` или SHARE/CONTACT/POLL/CALL
можно после проверки выполнить `/retry_dlq 70` с фактическим ID задачи.
Неизвестные поля, которые старая версия уже не сохранила, восстановить невозможно.

При остановке во время внешней отправки задача может стать `uncertain`. Это не
доказательство недоставки: проверьте получателя до `/retry_dlq ID force`.

### Возврат на старую версию

Нельзя просто запустить старый код с форматом 351. Пока новая версия ещё **не
начала** принимать и отправлять новые сообщения, можно остановить сервис и
восстановить согласованный снимок кода, конфигурации, БД, медиа и сессии.
После работы новой версии восстановление старого снимка может повторить уже
доставленные сообщения и потерять новые локальные задачи. Сначала сверяйте
доставки и сохраняйте текущий снимок; автоматического безопасного «отката времени»
здесь нет. Не удаляйте backup после одного успешного запуска.

## Что изменилось в 3.5.6

- SDK обновлён до **maxapi-python==2.5.0**, схема SQLite **351** не меняется.
- Удалён старый Telemax monkey-patch PyMax 2.4.1: PyMax 2.5.0 сам умеет
  загружать нативное фото при upload URL без `photoIds`.
- Добавлен SDK-тест этой ситуации с реальной логикой PyMax и мокированным HTTP.
- GitHub Actions workflow для unit/SDK-тестов добавляется отдельно через
  `.github/workflows/tests.yml` после разрешения workflow-изменений в GitHub.
- `constants.json`, MAX-сессия, `MIRROR_RULES`, очередь и DLQ не меняются.

Не устанавливайте 3.5.6 на production до успешного CI и ручного smoke-test
текста, фотографий и пересылки MAX → MAX на тестовых чатах.

## Что изменилось в 3.5.5

- Добавлены `MIRROR_RULES`: один MAX source-chat может независимо пересылаться в другой
  MAX chat через native forward и в произвольный Telegram chat/topic, включая forum
  topic в группе, отличной от базовой `TG_CHAT_ID`. Каждое назначение имеет отдельный
  durable job и собственный DLQ outcome.
- Для mirror MAX → MAX добавлена ID-based loop protection; `/mute` базового Telemax
  topic не отключает mirror rules. Повторная Telegram-копия может быть silent.
- Системные MAX-события (`CONTROL`, add/join/remove/leave и service/action events)
  отправляются в Telegram с `disable_notification=true`.
- Сообщение «топик не привязан к MAX» показывается один раз на Telegram topic и
  снова разрешается после успешного `/bind` или `/chat` в этом topic.
- Native photo upload для PyMax 2.4.1 получил compatibility patch: Telemax больше
  не превращает Telegram-фото в обычный `File` только из-за отсутствия `photoIds`
  в новом upload URL MAX.
- Опционально можно зеркалировать сообщения, отправленные своим MAX-аккаунтом через
  другие клиенты: `FORWARD_OWN_MAX_MESSAGES=true`. Сообщения, отправленные самим
  Telemax из Telegram, подавляются по точному MAX message ID, а не по тексту.


### Статус в General

Telemax снова создаёт, обновляет и закрепляет одно status-сообщение в General. Оно
обновляется каждые 15 минут и после перезапуска пытается переиспользовать ранее
сохранённый/pinned status message. Если сообщение удалено, создаётся новое. `/status`
остаётся доступен как ручная команда.

### Ошибки команд больше не DLQ

Ошибки ввода/валидации управляющих команд (`/clear_dlq` без `confirm`, неверный `/chat`,
`/mute` вне топика и т.п.) возвращаются пользователю обычным сообщением и завершают
command-job как обработанный. Они не создают `dead`/JSON diagnostic. Реальные ошибки
доставки и `uncertain` по-прежнему остаются в DLQ.

### PyMax update monitor

Раз в сутки Telemax проверяет PyPI и при наличии более новой версии анализирует GitHub
compare commit messages. Сам SDK **никогда не обновляется автоматически**. Обычная
minor/patch без важных признаков показывается только в `/status`. General и ntfy
получают одно уведомление на версию только при major-upgrade или явных признаках
security/auth/session/protocol/reconnect/data-loss/upload/breaking изменений. Ошибка
сети не влияет на работу моста; неудачная проверка повторяется позже.

### CONTROL add

`[Событие MAX: add]` отображается как `Добавление пользователя в группу`. Неизвестные
CONTROL-коды по-прежнему сохраняют исходное значение, чтобы не угадывать семантику.

### Фото Telegram → MAX

Telemax 3.5.5 использует нативный `pymax.Photo`, сохраняя тип вложения PHOTO.
В pinned PyMax 2.4.1 встроена проверка `photoIds` в URL загрузки, но MAX иногда
возвращает URL без этого параметра. Telemax устанавливает compatibility patch,
который извлекает photo token из ответа загрузки и отправляет нативное фото.
При `UploadError` до отправки сообщения задача повторяется как Photo, а не
превращается в обычный `File`. Неоднозначные ошибки после начала отправки
помечаются `uncertain`, чтобы избежать автоматического дублирования.

### ntfy и DLQ

Периодический 30-минутный spam удалён. Последнее уведомлённое число DLQ хранится в
`tm_meta`; ntfy отправляется один раз только при изменении количества `dead+uncertain`
(включая сообщение об очистке до нуля). General diagnostics остаются отдельными.

### Текст и небинарные вложения

SHARE отображается как URL, заголовок и описание; его превью не скачивается сервером
Telemax. CONTROL отображается как событие, CONTACT — как контактные поля,
POLL — как текстовый снимок вопроса/вариантов, CALL — как доступные метаданные звонка.
Интерактивные опросы и звонки между сервисами не синхронизируются.

Неизвестный тип заменяется явным текстовым маркером, а исходный объект сохраняется.
При возможности дополнительный JSON неизвестного типа записывается в
`dumps/errors/job-<ID>.json`. Ошибка записи диагностического файла не блокирует текст.

**Текст MAX всегда отправляется отдельной задачей от бинарных вложений.** Поэтому
ошибка файла не забирает с собой текст. Фото/видео могут по-прежнему группироваться
в альбом; при сбое такого альбома его файлы остаются для разбирательства в DLQ.
Старые смешанные задачи преобразуются при обработке/явном повторе, не задним числом
после подтверждённой доставки.

### Приём MAX: сначала inbox, затем SQLite

Callback сначала атомарно записывает JSON в `inbox/*.json`: запись файла, `fsync`,
переименование и `fsync` каталога. Отдельный обработчик переносит событие в SQLite,
а исходный файл удаляется **только после commit или подтверждения дубликата**.
Полная очередь или временная ошибка SQLite не требуют рестарта MAX-клиента.
Повторный импорт после аварии между commit и удалением файла дедуплицируется.

В `inbox/quarantine` сохраняются повреждённые/чужие конверты; их нужно разбирать
вручную. Они не удаляются и продолжают занимать квоту. Полные `.part`, оставшиеся
после аварии до переименования, восстанавливаются при первом обращении к inbox.

**Граница гарантий:** если недоступна и SQLite, и файловая запись, либо исчерпана
квота inbox/свободный диск, callback удерживает ещё не сохранённое событие в памяти
и повторяет запись, а журнал и ntfy сообщают об аварийном состоянии. Оно станет
устойчивым к перезапуску только после успешного `fsync`. Сбой/выключение процесса
до этого может потерять событие. При длительной остановке записи SDK также может
накапливать ожидающие callbacks в памяти; это не бесконечный буфер. Исправляйте
диск и права, а не запускайте циклический restart. События, не полученные процессом
вообще, мост не восстанавливает; на replay MAX нельзя полагаться.

### Параллельность и задержанные задачи

По умолчанию четыре обработчика для подготовки MAX и для каждого направления
отправки, три параллельных скачивания. Квота диска учитывает зарезервированное место
для активных скачиваний. Одновременно не выполняются две задачи одного вида для
одного маршрута. Один долгий запрос не держит общий HTTP-lock до своего завершения.

Ограничение **3,1 секунды между началами Telegram-запросов сохранено**: топики
находятся в одной supergroup и не дают независимых групповых лимитов. Ответ `429`
с `retry_after` останавливает новые запросы. Удаление ограничения не является
исправлением производительности. Важное изменение: долгий upload уже не держит
этот lock и не блокирует отправку в другую тему на всю длительность upload.

Ожидающая повторной попытки задача с будущим `next_at` больше не блокирует более
новые готовые задачи того же маршрута. **При сбоях порядок сообщений может измениться.**
Все повторные попытки, включая `count=False`, ограничены `RETRY_WINDOW_SECONDS`
от первой ошибки. По истечении задача становится `dead`, а не удаляется. `uncertain`
не повторяется автоматически. Явный `/retry_dlq` запускает новое окно повторов.
Если все рабочие слоты заняты тяжёлыми задачами, новые задачи всё ещё ждут слот;
параллельность ограничена, а не неограниченна.

### Хранение, дедупликация и освобождение места

Обслуживание раз в минуту удаляет завершённые/отменённые задачи старше `HISTORY_DAYS`
либо сверх `HISTORY_MAX_JOBS`. Очистка пакетная; это не жёсткая мгновенная квота
всего `.db`. Исходники/предки активных задач, `pending`, `running`, `dead` и `uncertain`
**не удаляются по сроку хранения**. Необработанная DLQ и сохраняемые архивные таблицы
требуют контроля оператором. Квота `QUEUE_LIMIT` ограничивает допуск новых входящих
рабочих задач; раскрытие события в несколько частей и служебные команды могут
временно увеличить число записей сверх неё. DLQ сама по себе допуск не блокирует.

Для удалённых задач сохраняются компактные ключи `tm_seen`, а не тела сообщений.
Они живут до `DEDUP_DAYS` после завершения, но ограничены `DEDUP_MAX_KEYS`: при
переполнении удаляются наиболее старые. **Дедупликация имеет ограниченное окно**;
очень старый повтор за его пределами может пройти повторно. Активная задача всегда
сохраняет собственный уникальный ключ.

Новые БД создаются с incremental auto-vacuum. Обслуживание выполняет checkpoint
WAL и освобождает свободные страницы небольшими порциями. Старые БД могут повторно
использовать свободные страницы, но не сразу уменьшать размер файла. Для физического
сжатия и включения incremental auto-vacuum у обновлённой старой БД:

```bash
# Выполняйте команды по одной; без `set -e`, чтобы ошибка не закрыла SSH shell.
cd /home/htpc/telemax
sudo systemctl stop telemax.service
./venv/bin/python telemax.py --compact-db
./venv/bin/python telemax.py --check
sudo systemctl start telemax.service
```

`--compact-db` сначала создаёт новую проверенную копию, проверяет запас диска,
затем выполняет VACUUM. Команда **не удаляет задачи** и не очищает DLQ. Для проверки
запаса используется консервативное требование: три размера текущей БД плюс
`MIN_FREE_MB`; реальные условия диска/большой WAL всё равно контролируйте. Если
команда не прошла — решите ошибку до следующего шага. Бэкапы автоматически не удаляются.

### Защита URL

Перед каждым прямым HTTPS-скачиванием и переходом редиректа проверяется адрес DNS
и фиксируется выбранный IP. Запрещены непубличные/специальные адреса, стандартные
NAT64 `64:ff9b::/96`, `64:ff9b:1::/48`, IPv4-mapped/translated, 6to4 и Teredo.

Прямое скачивание MAX по умолчанию **только IPv4** (`MEDIA_IPV4_ONLY=true`), чтобы не
пропускать неизвестный локальный network-specific NAT64-префикс. На IPv6-only
сервере это требует осознанной настройки: при разрешении IPv6 внесите все локальные
translation-префиксы в `BLOCKED_IPV6_PREFIXES` и ограничьте выход во внутренние сети
на уровне firewall. Произвольный префикс NAT64 невозможно определить по одному
`is_global`. Прокси, настроенный администратором для Telegram, — отдельная доверенная
граница; эти проверки относятся к URL вложений MAX.

## Полная конфигурация

Старые корректные ключи однофайловой 3.0/3.5.x сохраняются. Все дополнительные ключи
ниже имеют показанные значения по умолчанию; добавлять их необязательно. Поменяйте
примерные телефон/токен/ID перед использованием. Для обновления сохраните существующие
идентификаторы, а не подставляйте значения из примера.

```json
{
  "MAX_PHONE": "+79001234567",
  "TG_BOT_TOKEN": "123456789:REPLACE_WITH_REAL_BOT_TOKEN",
  "TG_CHAT_ID": "-1001234567890",
  "MY_MAX_ID": null,
  "TG_ALLOWED_USER_IDS": [123456789],
  "TG_ADMIN_USER_IDS": [123456789],
  "TG_PROXY": "socks5h://127.0.0.1:11080",
  "NTFY_URL": "",
  "MAX_MEDIA_MB": 49,
  "TG_DOWNLOAD_MB": 20,
  "MEDIA_DISK_LIMIT_MB": 2048,
  "MIN_FREE_MB": 256,
  "QUEUE_LIMIT": 50000,
  "HISTORY_DAYS": 30,
  "MAX_ATTEMPTS": 10,
  "ERROR_DUMP_LIMIT_MB": 256,
  "INBOX_LIMIT_MB": 512,
  "WORKERS": 4,
  "DOWNLOAD_WORKERS": 3,
  "RETRY_WINDOW_SECONDS": 86400,
  "HISTORY_MAX_JOBS": 10000,
  "DEDUP_DAYS": 90,
  "DEDUP_MAX_KEYS": 200000,
  "MEDIA_IPV4_ONLY": true,
  "BLOCKED_IPV6_PREFIXES": [],
  "PYMAX_UPDATE_CHECK": true,
  "PYMAX_UPDATE_CHECK_HOURS": 24,
  "FORWARD_OWN_MAX_MESSAGES": false,
  "MIRROR_RULES": []
}
```

Размеры `_MB` измеряются в MiB. Счётчики и сроки — положительные целые.
`WORKERS` и `DOWNLOAD_WORKERS`: от 1 до 16. `TG_DOWNLOAD_MB` ограничен 20 MiB и не
снимает ограничение Telegram cloud getFile. `MAX_ATTEMPTS` — число учитываемых
попыток, дополненное общим окном `RETRY_WINDOW_SECONDS`. `INBOX_LIMIT_MB` — квота
неимпортированных JSON, отдельно от медиа и диагностических дампов. Это всё равно
могут быть одни физические диск/файловая система.

`TG_ALLOWED_USER_IDS` разрешает отправку через ваш MAX-аккаунт. `TG_ADMIN_USER_IDS`
разрешает также управляющие команды; список администраторов не наследуется неявно.
Пустые списки отключают действия Telegram → MAX, но не MAX → Telegram. Все участники
группы, имеющие доступ к сообщениям, могут читать пересылаемую переписку.

Неизвестные и повторяющиеся ключи конфигурации отклоняются. `MEDIA_LIMIT_MB`,
`RETENTION_DAYS` и другие ключи из альтернативного старого комплекта не являются
синонимами. `NTFY_URL` необязателен, пустая строка отключает уведомления.
`PYMAX_UPDATE_CHECK` включает best-effort проверку PyPI/GitHub через `TG_PROXY`;
`PYMAX_UPDATE_CHECK_HOURS` задаёт период, по умолчанию 24 часа. Новая версия SDK
сама не устанавливается: обычная minor/patch только отображается в `/status`, а
General/ntfy уведомляются лишь при признаках security/auth/session/protocol/reconnect/
data-loss/upload/breaking изменений либо major-upgrade.
`FORWARD_OWN_MAX_MESSAGES=false` — безопасный default. При `true` Telemax пытается
зеркалировать в Telegram сообщения, отправленные этим же MAX-аккаунтом через другие
официальные/сторонние MAX-клиенты. Возможность зависит от того, присылает ли MAX такое
событие текущей PyMax-сессии. Собственные отправки Telemax фильтруются по точному ID.


### Дополнительное зеркалирование MAX → MAX / Telegram

`MIRROR_RULES` задаёт независимый fan-out для конкретных MAX-чатов. Для каждого
исходного сообщения создаются отдельные durable jobs `mirror_max` и/или `mirror_tg`;
ошибка одного назначения не блокирует остальные. MAX → MAX использует нативный
`client.forward_message()`, поэтому оригинальные вложения MAX не скачиваются и не
загружаются повторно.

Пример правила (фрагмент `constants.json`):

```text
"MIRROR_RULES": [
  {
    "SOURCE_MAX_CHAT_ID": -111111111,
    "TARGET_MAX_CHAT_ID": -222222222,
    "TARGET_TG_CHAT_ID": -1003333333333,
    "TARGET_TG_THREAD_ID": 456,
    "NORMAL_FORWARD": true,
    "INCLUDE_OWN_MESSAGES": false,
    "FORWARD_SYSTEM_EVENTS": false,
    "SILENT_TG": true
  }
]
```

`TARGET_TG_CHAT_ID` может быть **другой Telegram-группой**, не базовой `TG_CHAT_ID`.
Если это forum supergroup, `TARGET_TG_THREAD_ID` указывает существующий topic этой
внешней группы. Для обычного Telegram-чата задайте `null`. Bot должен быть добавлен
в этот чат и иметь право писать в выбранный topic; Telemax не создаёт внешний topic.

`NORMAL_FORWARD=false` отключает для source-чата только обычный маршрут в базовый
Telemax topic. `INCLUDE_OWN_MESSAGES=true` разрешает mirror-rule для сообщений,
отправленных вашим MAX-аккаунтом через другой клиент, даже если глобальный
`FORWARD_OWN_MAX_MESSAGES=false`. Сообщения, созданные самим Telemax, подавляются по
точному returned MAX message ID, включая сообщения от `mirror_max`, поэтому цепочка
mirror rules не зацикливается.

`FORWARD_SYSTEM_EVENTS=false` не зеркалирует add/join/remove/control события в
дополнительные назначения. `SILENT_TG=true` отправляет дополнительную Telegram-копию
без push-уведомления. Системные события всегда silent в Telegram. `/mute` относится
только к обычному topic в базовой группе и не отключает mirror rules.


### Как получить ID для MIRROR_RULES

#### SOURCE_MAX_CHAT_ID и TARGET_MAX_CHAT_ID

Если чат уже известен Telemax, проще всего посмотреть сохранённые маршруты:

```bash
sqlite3 /home/htpc/telemax/telegram_queue.db "
SELECT max_id,thread_id,name,type
FROM tm_routes
ORDER BY name;
"
```

`max_id` — именно MAX chat ID, который нужен в `SOURCE_MAX_CHAT_ID` или
`TARGET_MAX_CHAT_ID`. Не подставляйте MAX user ID вместо chat ID.

Если нужного MAX-чата ещё нет в `tm_routes`, остановите Telemax и однократно получите
список чатов через ту же сохранённую PyMax-сессию:

```bash
sudo systemctl stop telemax.service
cd /home/htpc/telemax

./venv/bin/python - <<'PYMAX'
import asyncio, json
from pathlib import Path
from pymax import Client
from pymax.config import ExtraConfig

root = Path('/home/htpc/telemax')
cfg = json.loads((root / 'constants.json').read_text(encoding='utf-8'))

async def main():
    client = Client(
        phone=cfg['MAX_PHONE'],
        work_dir=str(root / 'session_cache'),
        extra_config=ExtraConfig(proxy=None),
    )
    await client.connect()
    try:
        chats = {c.id: c for c in (client.chats or [])}
        for chat in await client.fetch_chats():
            chats[chat.id] = chat
        for chat_id, chat in sorted(
            chats.items(), key=lambda item: str(getattr(item[1], 'title', '') or '').lower()
        ):
            print(f"{chat_id}\t{getattr(chat, 'type', '')}\t{getattr(chat, 'title', '') or ''}")
    finally:
        await client.close()

asyncio.run(main())
PYMAX
```

После получения ID снова запустите сервис. Если сессия действительна, повторный SMS
не нужен.

#### TARGET_TG_CHAT_ID и TARGET_TG_THREAD_ID внешней Telegram-группы

1. Добавьте **того же Telegram-бота**, чей token находится в `TG_BOT_TOKEN`, во
   внешнюю группу. Для существующего topic боту достаточно права отправлять сообщения;
   Telemax не создаёт внешний topic.
2. Остановите Telemax, чтобы одновременно не работали два `getUpdates` consumer:

```bash
sudo systemctl stop telemax.service
```

3. В нужном внешнем topic отправьте команду `/mirrorprobe` боту. Команда нужна также
   при включённом Telegram privacy mode.
4. Выполните из `/home/htpc/telemax` следующий probe. Token читается из файла и не
   печатается в командной строке:

```bash
cd /home/htpc/telemax
python3 - <<'TGPROBE'
import json, subprocess
from pathlib import Path

cfg = json.loads(Path('constants.json').read_text(encoding='utf-8'))
url = f"https://api.telegram.org/bot{cfg['TG_BOT_TOKEN']}/getUpdates"
proxy = cfg.get('TG_PROXY', 'socks5h://127.0.0.1:11080')
curl_config = (
    f'url = "{url}"\n'
    f'proxy = "{proxy}"\n'
    'silent\nshow-error\nmax-time = 30\n'
)
result = subprocess.run(
    ['curl', '-q', '--config', '-'], input=curl_config.encode(),
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
)
data = json.loads(result.stdout)
if not data.get('ok'):
    raise SystemExit(data)
for update in data.get('result', [])[-50:]:
    message = update.get('message') or {}
    chat = message.get('chat') or {}
    if message:
        print(
            'chat_id=', chat.get('id'),
            'title=', chat.get('title'),
            'thread_id=', message.get('message_thread_id'),
            'text=', message.get('text'),
        )
TGPROBE
```

Строка с `/mirrorprobe` даст:

- `chat_id` → `TARGET_TG_CHAT_ID`;
- `thread_id` → `TARGET_TG_THREAD_ID` для forum topic.

Если назначение — обычная группа без topics, задайте `TARGET_TG_THREAD_ID: null`.
Вызов `getUpdates` без повышенного `offset` сам по себе не подтверждает/удаляет update;
после проверки запустите Telemax обратно:

```bash
sudo systemctl start telemax.service
```


## Чистая установка — только если установки действительно ещё нет

Не используйте этот раздел вместо обновления существующей БД.
Пример нового каталога: `/home/htpc/telemax-3.5.6`, пользователь `htpc`.

1. Нужны Python 3.10+, venv, `curl`, CA certificates, а для приведённых команд —
   `sqlite3`, `tar`, systemd. Уже настроенный SOCKS5 должен слушать `127.0.0.1:11080`
   либо адрес из `TG_PROXY`. Установка Telemax не устанавливает сам прокси.
   На HTPC используется `socks5h://127.0.0.1:11080`: это мост к USB/WAN3,
   который должен быть установлен отдельно. Не переносите весь `telemax.service`
   в namespace WAN3: соединения MAX остаются в основной сети WAN1.
2. Создайте каталог, положите три файла релиза и `constants.json` по примеру выше.
3. Подготовьте окружение и пустую БД:

```bash
# Выполняйте команды по одной; без `set -e`, чтобы ошибка не закрыла SSH shell.
umask 077
mkdir -p /home/htpc/telemax-3.5.6
cd /home/htpc/telemax-3.5.6
python3 -c 'import sys; assert sys.version_info >= (3,10)'
python3 -m venv venv
./venv/bin/python -I ~/distros/telemax/build_deps.py build --sdk 2.5.1
./venv/bin/python -m pip check
./venv/bin/python -m pip freeze > requirements.installed.txt
chmod 600 constants.json
./venv/bin/python telemax.py --check-config
./venv/bin/python -m unittest -v telemax_test
./venv/bin/python telemax.py --init
./venv/bin/python telemax.py --check
./venv/bin/python telemax.py
```

Для установки нужен доступный WAN3 SOCKS5 и актуальный checkout в ~/distros/telemax.
При недоступности прокси не переключайтесь на WAN1. TG_PROXY относится к runtime,
а сборщик использует свой параметр --proxy (по умолчанию тот же WAN3).
requirements.installed.txt в venv фиксирует реально установленный набор, но не полный lock.

При первом интерактивном запуске завершите авторизацию MAX, проверьте журнал и
`/status`, затем остановите процесс Ctrl+C. Это действие для **пустой установки**;
обновление сохраняет сессию. `--init` не перезаписывает существующий файл БД.

Telegram: используйте forum supergroup; бот должен уметь управлять топиками и
отправлять сообщения/медиа. Нельзя одновременно использовать другой poller с тем
же токеном. Если настроен webhook, уберите его самостоятельно, не отбрасывая pending
updates. Приложение не выполняет такие внешние изменения автоматически.

### Systemd для чистой установки

`/etc/systemd/system/telemax.service`:

```ini
[Unit]
Description=Telemax MAX-Telegram bridge
Wants=network-online.target
After=network-online.target

[Service]
Type=notify
User=htpc
Group=htpc
WorkingDirectory=/home/htpc/telemax-3.5.6
ExecStart=/home/htpc/telemax-3.5.6/venv/bin/python /home/htpc/telemax-3.5.6/telemax.py
Restart=on-failure
RestartSec=10
WatchdogSec=30
TimeoutStopSec=90
UMask=0077
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

Для существующей установки оставьте её фактические `WorkingDirectory`/`ExecStart`
и рабочий venv, не заменяйте их путём из clean-install-примера.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now telemax.service
sudo journalctl -u telemax.service -n 80 --no-pager
```

## Команды Telegram

| Команда | Действие |
| --- | --- |
| `/status` | Версия, соединение, доставка, очередь, состояние inbox. |
| `/dlq` | Ошибки с временем сообщения, адресатом и путём JSON при его наличии. |
| `/retry_dlq ID` | Повтор конкретной `dead` задачи; текст небинарных вложений больше не блокируется. |
| `/retry_dlq` | Повтор всех `dead`, но не `uncertain`. Не используйте вслепую для массовой очереди. |
| `/retry_dlq ID force` | Осознанный повтор `uncertain`, возможен дубль. |
| `/clear_dlq confirm` | Отмена задач DLQ; это намеренный отказ от доставки. |
| `/alias Имя` | Изменение имени привязанного топика. |
| `/bind MAX_CHAT_ID` | Привязка текущего топика к ID чата, не пользователя MAX. |
| `/chat MAX_USER_ID Имя` или `/chat +79991234567 Имя` | Новый/существующий личный маршрут; без автоматического приветствия. |
| `/mute` / `/unmute` | Внутри топика — выключить/включить MAX → Telegram. |
| `/mute TOPIC_ID` / `/unmute TOPIC_ID` | То же из General, с Telegram topic ID. |
| `/muted` | Список выключенных направлений. |

Команды изменения маршрутов/состояния требуют admin-списка. Mute не отключает
ответы Telegram → MAX, не отменяет уже начатый внешний запрос и не воспроизводит
накопленные за время mute сообщения после unmute. Политика хранится в `tm_meta`.
Поиск MAX по телефону зависит от того, доступен ли соответствующий пользователь
этому аккаунту; `/chat` не обходит приватность сервиса.

## Эксплуатация и диагностика

`--check-config`: конфигурация + установленный SDK + curl; без сетевых запросов и БД.
`--check`: дополнительно read-only проверка формата/целостности БД, без изменения
состояний задач. CLI-команды upgrade/init/compact работают офлайн под блокировкой
экземпляра; остановка сервиса всё равно обязательна.

`/status` и сообщения об ошибках сами зависят от доступности SQLite и Telegram.
При отказе хранилища опирайтесь на `journalctl`, свободное место и ntfy, если он
настроен. Watchdog означает живой процесс, а не гарантированную доставку.

`dumps/errors/job-<ID>.json` содержит исходный SDK message model/Telegram update,
контекст маршрута и данные задачи. Это не сырой сетевой пакет. Для старых задач
доступны только ранее сохранённые поля. Полные JSON, inbox, БД, сессия и backups
содержат личную информацию. Каталоги создаются с `0700`, файлы — с `0600`.
Не коммитьте их в Git. У активной ошибочной задачи данные не очищаются по возрасту.
Ошибка квоты дампов не означает, что сообщение удалено из БД.

Логи ротируются: до 5 MiB на файл, три резервных файла. JSON-дампы и медиа имеют
отдельные бюджеты/очистку. Контролируйте общий свободный диск, число `dead`/
`uncertain`, размер inbox/quarantine и возраст старейшей задачи. Ни автоочистка,
ни увеличенная квота не заменяют устранение постоянной ошибки доступа или хранения.

## Проверки перед доверием переписке

Тесты используют временные БД, заглушки API и локальный HTTP-сервер для curl.
Дополнительные контрактные тесты требуют установленного SDK 2.5.1; без него они
явно пропускаются. Наличие успешных локальных тестов **не означает** проверку
живых аккаунтов. Проверьте вручную текст/файл в обе стороны, SHARE/CONTROL,
повтор старой DLQ, mute и новый личный чат. Не обещается exactly-once доставка.

## Первичные источники контрактов

- [PyMax 2.4.1: SHARE](https://github.com/MaxApiTeam/PyMax/blob/v2.4.1/src/pymax/types/domain/attachments/share.py),
  [CONTACT](https://github.com/MaxApiTeam/PyMax/blob/v2.4.1/src/pymax/types/domain/attachments/contact.py),
  [POLL](https://github.com/MaxApiTeam/PyMax/blob/v2.4.1/src/pymax/types/domain/attachments/poll.py),
  [CALL](https://github.com/MaxApiTeam/PyMax/blob/v2.4.1/src/pymax/types/domain/attachments/call.py).
- [Telegram Bot FAQ: лимиты групп](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this).
- [SQLite auto-vacuum](https://sqlite.org/pragma.html#pragma_auto_vacuum), [VACUUM](https://sqlite.org/lang_vacuum.html).
- [RFC 6052: IPv4-embedded IPv6 и network-specific prefixes](https://datatracker.ietf.org/doc/html/rfc6052).
