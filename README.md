# HTTP Status Monitor

HTTP Status Monitor это учебный проект для пошаговой автоматизации проверки HTTP-сервисов с использованием Python, Docker и Ansible.

Проект выполняется в три этапа:

1. Разработка Python-скрипта для проверки HTTP-статусов.
2. Контейнеризация скрипта с помощью Docker.
3. Автоматизация установки Docker и запуска контейнера с помощью Ansible.

На ткущем этапе реализован первый раздел: Python-скрипт, который выполняет HTTP-запросы, классифицирует HTTP-статусы и по-разному обрабатывает успешные и ошибочные ответы.

---

## Структура проекта

```text
http-status-monitor/
├── 01-script/
│   ├── status_monitor.py
│   └── requirements.txt
├── 02-docker/
├── 03-ansible/
├── README.md
└── .gitignore
```

---

## Раздел 1. Работа со скриптом

В первом разделе реализован скрипт `status_monitor.py`.

Скрипт выполняет 5 HTTP-запросов к тестовому сервису и обрабатывает разные классы HTTP-статусов:

```text
| Класс статуса | Диапазон | Поведение скрипта |

| `1xx` | `100–199` | логирует статус-код и тело ответа |
| `2xx` | `200–299` | логирует статус-код и тело ответа |
| `3xx` | `300–399` | логирует статус-код и тело ответа |
| `4xx` | `400–499` | генерирует исключение `HttpStatusCheckError` |
| `5xx` | `500–599` | генерирует исключение `HttpStatusCheckError` |
```

По умолчанию скрипт обращается к сервису:

```text
https://httpstat.us
```

---

## Установка зависимостей

Для HTTP-запросов используется библиотека `requests`.

Установить зависимости:

```bash
python3 -m pip install -r 01-script/requirements.txt
```

Файл `01-script/requirements.txt`:

```text
requests==2.32.3
```

---

## Запуск

Запуск из корня проекта:

```bash
python3 01-script/status_monitor.py
```

Также можно сделать скрипт исполняемым:

```bash
chmod +x 01-script/status_monitor.py
./01-script/status_monitor.py
```

---

## Пример успешной проверки логики

Из моей сети `https://httpstat.us` работал корректно не для всех статус-кодов, поэтому я переопределил  целевой сервис через переменную окружения, чтобы проверить работу скрипта. По умолчанию используется `https://httpstat.us`, но можно выбрать лбой сервис с похожим функционалом.

```bash
TARGET_SERVICE_URL=https://httpbin.org/status python3 01-script/status_monitor.py
```

Пример вывода:

```text
2026-05-09 14:40:07,203 | INFO | Starting HTTP status monitor
2026-05-09 14:40:07,204 | INFO | Target Service: https://httpbin.org/status
2026-05-09 14:40:07,204 | INFO | Sending request | url=https://httpbin.org/status/102
2026-05-09 14:40:12,675 | INFO | Received 1xx response | status_code=102 | body=''
2026-05-09 14:40:12,678 | INFO | Sending request | url=https://httpbin.org/status/204
2026-05-09 14:40:13,386 | INFO | Received 2xx response | status_code=204 | body=''
2026-05-09 14:40:13,389 | INFO | Sending request | url=https://httpbin.org/status/303
2026-05-09 14:40:14,242 | INFO | Received 3xx response | status_code=303 | body=''
2026-05-09 14:40:14,244 | INFO | Sending request | url=https://httpbin.org/status/404
2026-05-09 14:40:15,031 | ERROR | Status check failed | status_code=404 | error=HTTP status check failed | status_class=4xx | status_code=404 | body=''
2026-05-09 14:40:15,033 | INFO | Sending request | url=https://httpbin.org/status/500
2026-05-09 14:40:15,897 | ERROR | Status check failed | status_code=500 | error=HTTP status check failed | status_class=5xx | status_code=500 | body=''
2026-05-09 14:40:15,899 | INFO | HTTP Status monitor finished
```

---

## Обработка ошибок

Скрипт различает две категории проблем.

### HTTP status error

Это ситуация, когда сервер ответил, но вернул ошибочный статус:

```text
404 Not Found
500 Internal Server Error
```

В этом случае скрипт генерирует исключение:

```python
HttpStatusCheckError
```

Пример лога:

```text
ERROR | Status check failed | status_code=404 | error=HTTP status check failed | status_class=4xx | status_code=404 | body=''
```

### Network error

Это ситуация, когда HTTP ответ вообще не был получен:

```text
TLS error
connection reset
timeout
DNS error
remote disconnected
```

В этом случае скрипт генерирует `RuntimeError` с описанием сетевой проблемы.

Пример лога:

```text
ERROR | Status check failed | status_code=404 | error=Network error while requesting https://httpstat.us/404: ...
```

---

## Команды для проверки

Обычный запуск по условию задания:

```bash
python3 01-script/status_monitor.py
```

Диагностический запуск через любой тестовый сервис:

```bash
TARGET_SERVICE_URL=https://httpbin.org/status python3 01-script/status_monitor.py
```

Проверка доступности сервсов через `curl`:

```bash
curl -i https://httpstat.us/204
curl -i https://httpbin.org/status/204
```
