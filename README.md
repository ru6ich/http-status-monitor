# HTTP Status Monitor

HTTP Status Monitor это учебный проект для пошаговой автоматизации проверки HTTP-сервисов с использованием Python, Docker и Ansible.

Проект выполняется в три этапа:

1. Разработка Python-скрипта для проверки HTTP-статусов.
2. Контейнеризация скрипта с помощью Docker.
3. Автоматизация сборки Docker-образа и запуска контейнера с помощью Ansible.

На текущем этапе реализованы все три раздела: Python-скрипт, Docker-образ для его запуска и Ansible playbook, который автоматизирует сборку образа, запуск контейнера и проверку результата через логи.

---

## Структура проекта

```text
http-status-monitor/
├── 01-script/
│   ├── status_monitor.py
│   └── requirements.txt
├── 02-docker/
│   ├── Dockerfile
│   ├── status_monitor.py
│   └── requirements.txt
├── 03-ansible/
│   ├── inventory.ini
│   └── playbook.yml
├── README.md
└── .gitignore
```

---

## Раздел 1. Работа со скриптом

В первом разделе реализован скрипт `status_monitor.py`.

Скрипт выполняет 5 HTTP-запросов к тестовому сервису и обрабатывает разные классы HTTP-статусов:

```text
| Класс статуса | Диапазон | Поведение скрипта |
|---|---:|---|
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

## Запуск скрипта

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

Из моей сети `https://httpstat.us` работал корректно не для всех статус-кодов, поэтому я переопределил целевой сервис через переменную окружения, чтобы проверить работу скрипта. По умолчанию используется `https://httpstat.us`, но можно выбрать любой сервис с похожим функционалом.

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

Это ситуация, когда HTTP-ответ вообще не был получен:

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

## Раздел 2. Работа с Docker

Во втором разделе скрипт из первого этапа упакован в Docker-образ.

Dockerfile находится в директории:

```text
02-docker/Dockerfile
```

Образ собирается на базе официального образа Ubuntu 22.04:

```dockerfile
FROM ubuntu:22.04
```

Внутри контейнера устанавливаются:

- Python 3;
- pip;
- системные сертификаты для HTTPS-запросов;
- зависимости из `requirements.txt`.

После запуска контейнера автоматически выполняется скрипт `status_monitor.py`.

---

## Сборка Docker-образа

Перейти в директорию второго этапа:

```bash
cd 02-docker
```

Собрать образ:

```bash
docker build -t http-status-monitor:section2 .
```

Проверить, что образ появился локально:

```bash
docker images | grep http-status-monitor
```

---

## Запуск контейнера

Запустить контейнер:

```bash
docker run --name http-status-monitor-section2 http-status-monitor:section2
```

Контейнер выполнит скрипт и завершится. Это нормальное поведение для одноразовая проверка HTTP-статусов.

---

## Проверка через docker logs

По условию задания результат работы нужно проверить через `docker logs`.

```bash
docker logs http-status-monitor-section2
```

В логах должен быть вывод скрипта: отправленные запросы, полученные статусы, ошибки для `4xx` и `5xx`, а также возможные сетевые ошибки.

Если нужно запустить контейнер повторно, старый контейнер с таким именем нужно удалить:

```bash
docker rm http-status-monitor-section2
```

После этого можно снова выполнить:

```bash
docker run --name http-status-monitor-section2 http-status-monitor:section2
docker logs http-status-monitor-section2
```

---

## Запуск контейнера с другим тестовым сервисом

Как и в локальном запуске, целевой сервис можно переопределить через переменную окружения.

```bash
docker rm http-status-monitor-section2

docker run \
  --name http-status-monitor-section2 \
  -e TARGET_SERVICE_URL=https://httpbin.org/status \
  http-status-monitor:section2
```

Проверить результат:

```bash
docker logs http-status-monitor-section2
```

---

## Раздел 3. Работа с Ansible

В третьем разделе запуск через Docker автоматизирован с помощью Ansible.

Файлы третьего этапа находятся в директории:

```text
03-ansible/
├── inventory.ini
└── playbook.yml
```

`inventory.ini` описывает, где выполнять playbook. В этом проекте используется локальный запуск:

```ini
[local]
localhost ansible_connection=local
```

---

## Что делает playbook

Playbook `03-ansible/playbook.yml` выполняет следующие шаги:

1. Показывает информацию о целевой системе и Docker context.
2. Устанавливает базовые зависимости через `dnf`.
3. Проверяет установленный Docker.
4. Запускает и включает `docker.service`.
5. Собирает Docker-образ из директории `02-docker`.
6. Удаляет старый контейнер с таким же именем, если он существует.
7. Запускает новый контейнер.
8. Проверяет exit code контейнера.
9. Получает логи контейнера через `docker logs`.
10. Завершает playbook с ошибкой, если контейнер завершился с ненулевым exit code.

Playbook рассчитан на локальный запуск на Fedora 43.

---

## Запуск Ansible playbook

Из корня проекта:

```bash
ansible-playbook -i 03-ansible/inventory.ini 03-ansible/playbook.yml -K
```

Флаг `-K` нужен, чтобы Ansible запросил пароль для `sudo`, так как playbook управляет системными пакетами и сервисом Docker.

---

## Пример успешного выполнения Ansible

При успешном запуске Ansible должен завершиться без ошибок:

```text
PLAY RECAP *********************************************************************
localhost                  : ok=16   changed=3    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

Также playbook проверяет код завершения контейнера:

```text
"container_exit_code_result.stdout": "0"
```

`0` означает, что контейнер завершился успешно.

---

## Пример логов контейнера через Ansible

Playbook получает логи контейнера командой `docker logs` и выводит их в результате выполнения:

```text
2026-05-12 08:27:45,154 | INFO | Starting HTTP status monitor
2026-05-12 08:27:45,155 | INFO | Target Service: https://httpbin.org/status
2026-05-12 08:27:45,155 | INFO | Sending request | url=https://httpbin.org/status/102
2026-05-12 08:27:45,912 | INFO | Received 1xx response | status_code=102 | body=''
2026-05-12 08:27:45,912 | INFO | Sending request | url=https://httpbin.org/status/204
2026-05-12 08:27:46,627 | INFO | Received 2xx response | status_code=204 | body=''
2026-05-12 08:27:46,627 | INFO | Sending request | url=https://httpbin.org/status/303
2026-05-12 08:27:47,762 | INFO | Received 3xx response | status_code=303 | body=''
2026-05-12 08:27:47,763 | INFO | Sending request | url=https://httpbin.org/status/404
2026-05-12 08:27:48,429 | ERROR | Status check failed | status_code=404 | error=HTTP status check failed | status_class=4xx | status_code=404 | body=''
2026-05-12 08:27:48,430 | INFO | Sending request | url=https://httpbin.org/status/500
2026-05-12 08:27:49,174 | ERROR | Status check failed | status_code=500 | error=HTTP status check failed | status_class=5xx | status_code=500 | body=''
2026-05-12 08:27:49,175 | INFO | HTTP Status monitor finished
```

В логах есть `ERROR` для `404` и `500`, но это ожидаемое поведение скрипта: эти статусы специально используются для проверки обработки `4xx` и `5xx`.

---

## Команды для проверки

Обычный запуск скрипта:

```bash
python3 01-script/status_monitor.py
```

Диагностический запуск скрипта через любой тестовый сервис:

```bash
TARGET_SERVICE_URL=https://httpbin.org/status python3 01-script/status_monitor.py
```

Проверка доступности сервисов через `curl`:

```bash
curl -i https://httpstat.us/204
curl -i https://httpbin.org/status/204
```

Сборка Docker-образа:

```bash
cd 02-docker
docker build -t http-status-monitor:section2 .
```

Запуск контейнера и просмотр логов:

```bash
docker run --name http-status-monitor-section2 http-status-monitor:section2
docker logs http-status-monitor-section2
```

Запуск контейнера через `httpbin`:

```bash
docker rm http-status-monitor-section2

docker run \
  --name http-status-monitor-section2 \
  -e TARGET_SERVICE_URL=https://httpbin.org/status \
  http-status-monitor:section2

docker logs http-status-monitor-section2
```

Запуск Ansible playbook:

```bash
ansible-playbook -i 03-ansible/inventory.ini 03-ansible/playbook.yml -K
```