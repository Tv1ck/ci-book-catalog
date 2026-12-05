# Каталог книг

REST API на Python 3.11 і FastAPI. Через API можна додати книгу, переглянути список, знайти, змінити або видалити книгу за її ідентифікатором. Записи зберігаються в пам’яті й очищаються після перезапуску сервісу.

## Запуск у Docker

Відкрийте термінал у папці з `Dockerfile` і виконайте:

```powershell
docker build -t ci-book-catalog:latest .
docker run --rm -p 127.0.0.1:8000:8000 ci-book-catalog:latest
```

Swagger UI доступний за адресою http://127.0.0.1:8000/docs, схема OpenAPI - за адресою http://127.0.0.1:8000/openapi.json. Список книг на початку порожній. Щоб зупинити контейнер, натисніть Ctrl+C.

## Тести

У терміналі з Python 3.11 виконайте в корені проєкту:

```powershell
python -m pip install -r requirements-test.txt
python -m unittest -v
```

## Azure Pipelines

Пайплайн використовує файл `azure-pipelines.yaml` і запускається після `push` у гілку `main`. Для публікації налаштуйте підключення `DockerHub` типу Docker Registry, створіть репозиторій `ci-book-catalog` у Docker Hub і задайте в Azure Pipelines змінну `dockerHubNamespace` зі своїм Docker ID. Після успішного проходження тестів пайплайн збере образ і опублікує його з тегом `latest`.