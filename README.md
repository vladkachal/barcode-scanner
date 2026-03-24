# BarcodeScanner

Telegram-бот для распознавания штрихкодов и номеров заказов на изображениях
с последующей записью результатов в Google Sheets.

---

## Функциональность

Бот работает в Telegram-группе и:

- принимает фотографии только в заданной теме (thread);
- распознаёт:
  - штрихкоды;
  - номера заказов (формат: `12345678-9012-3`);
- отправляет результат пользователю;
- сохраняет данные в Google Таблицу.

---

## Архитектура

Проект разделён на независимые модули:

- `core/` — конфигурация и логирование;
- `bot/` — Telegram-бот (python-telegram-bot);
- `recognition/` — модуль распознавания (с возможностью запуска через CLI);
- `integrations/` — интеграции (Google Sheets).

---

## Ограничения

Так как это тестовое задание, некоторые аспекты намеренно упрощены:

- интеграция с Google Sheets выполняется синхронно  
  (в production должна быть вынесена в background worker / очередь);
- логирование не достаточно подробное;
- обработка ошибок в модуле распознавания минимальная;
- не сохраняются проблемные изображения для дальнейшего анализа;
- нет подробных комментариев;
- нет тестов.

---

## Требования

Перед запуском убедитесь, что установлены:

- Docker >= 4.22  
- Docker Compose >= 2.20  

---

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/vladkachal/barcode-scanner.git
cd barcode-scanner
````

---

### 2. Настройка окружения

Скопируйте файл:

```bash
cp .env.template .env
```

Заполните переменные:

```
BOT_TOKEN=
TG_TARGET_THREAD_ID=
GOOGLE_CREDENTIALS_PATH=./google-credentials.json
GOOGLE_SPREADSHEET_ID=
```

---

### Где взять значения

#### BOT_TOKEN

Получить у BotFather в Telegram.

---

#### TG_TARGET_THREAD_ID

ID темы (thread), в которой должен работать бот. Как получить:

* включить логирование;
* отправить сообщение в нужной теме;
* посмотреть `message_thread_id` в логах.

---

#### GOOGLE_SPREADSHEET_ID

ID таблицы берётся из URL:

```
https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit
```

---

#### GOOGLE_CREDENTIALS_PATH

Путь до JSON-файла сервисного аккаунта Google. Как получить:

1. Создать проект в Google Cloud.
2. Включить Google Sheets API.
3. Создать Service Account.
4. Скачать JSON-ключ.
5. Выдать доступ к таблице (share) на email сервисного аккаунта.

---

### 3. Запуск через Docker

```bash
export COMPOSE_FILE=./docker/compose.yaml
docker compose up -d --build
```
