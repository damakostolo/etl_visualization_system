# Програмно-апаратна система опрацювання та візуалізації даних із використанням ETL-процесів

Це локальний дипломний прототип ETL-системи. Проєкт зчитує CSV та JSON файли, перевіряє і очищує записи, завантажує сирі та оброблені дані у PostgreSQL, формує агреговану аналітику та показує результат у вебпанелі з Chart.js.

## 1. Технології

- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy ORM
- pandas
- Pydantic
- Jinja2
- HTML, CSS, JavaScript
- Chart.js
- pytest

## 2. Структура проєкту

```text
etl_visualization_system/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── etl/
│   │   ├── extractor.py
│   │   ├── transformer.py
│   │   ├── loader.py
│   │   └── pipeline.py
│   ├── routers/
│   │   ├── data.py
│   │   ├── analytics.py
│   │   └── etl.py
│   ├── static/
│   │   ├── styles.css
│   │   └── dashboard.js
│   └── templates/
│       └── dashboard.html
├── data/
│   ├── sample_data.csv
│   └── sample_data.json
├── tests/
├── .env.example
├── init.sql
├── README.md
└── requirements.txt
```

## 3. Локальний запуск

Перед запуском має бути встановлено PostgreSQL. Створіть базу даних і користувача або використайте наявного користувача PostgreSQL.

Приклад створення бази через `psql`:

```bash
psql -U postgres
```

```sql
CREATE DATABASE etl_db;
ALTER USER postgres WITH PASSWORD 'etl_password';
\q
```

Створіть віртуальне середовище та встановіть залежності:

```bash
cd etl_visualization_system
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux або macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Створіть файл `.env`:

```bash
cp .env.example .env
```

Для Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Перевірте параметри у `.env`:

```env
POSTGRES_DB=etl_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=etl_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

Запустіть FastAPI:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Після запуску відкрийте:

- Dashboard: [http://localhost:8000](http://localhost:8000)
- API документація: [http://localhost:8000/docs](http://localhost:8000/docs)

Таблиці створюються автоматично під час старту застосунку. Файл `init.sql` залишено як SQL-опис структури бази для дипломної роботи або ручної ініціалізації.

## 4. Завантаження seed-файлів

Seed-файли вже є в директорії `data/`:

- `data/sample_data.csv`
- `data/sample_data.json`

Щоб завантажити їх через dashboard:

1. Відкрийте [http://localhost:8000](http://localhost:8000).
2. Натисніть `Run CSV ETL` для CSV файлу.
3. Натисніть `Run JSON ETL` для JSON файлу.
4. Після виконання ETL KPI, графіки, таблиця записів і журнал оновляться автоматично.

Щоб завантажити CSV через API:

```bash
curl -X POST http://localhost:8000/etl/run \
  -H "Content-Type: application/json" \
  -d "{\"source_name\":\"Sample CSV\",\"source_type\":\"csv\",\"source_path\":\"data/sample_data.csv\"}"
```

Щоб завантажити JSON через API:

```bash
curl -X POST http://localhost:8000/etl/run \
  -H "Content-Type: application/json" \
  -d "{\"source_name\":\"Sample JSON\",\"source_type\":\"json\",\"source_path\":\"data/sample_data.json\"}"
```

Для власного seed-файлу покладіть файл у `data/`, наприклад `data/my_seed.csv`, і передайте цей шлях у `source_path`.

Перед повторним завантаженням можна очистити дані:

```bash
curl -X DELETE http://localhost:8000/data/clear
```

Або натиснути `Clear Data` на dashboard.

## 5. API endpoints

```bash
GET    /health
POST   /etl/run
GET    /data
GET    /analytics/summary
GET    /analytics/by-category
GET    /analytics/by-date
GET    /etl/logs
DELETE /data/clear
```

Приклад перевірки стану:

```bash
curl http://localhost:8000/health
```

Приклад отримання оброблених даних:

```bash
curl "http://localhost:8000/data?limit=20"
```

Приклад фільтрації:

```bash
curl "http://localhost:8000/data?category=Sales&date_from=2026-05-01&date_to=2026-05-31"
```

## 6. Тестування

Тести використовують SQLite test database, тому для них не обов'язково запускати PostgreSQL:

```bash
pytest
```

Тести перевіряють:

- видалення дублікатів у transformer;
- відхилення некоректних дат;
- відхилення від'ємних або порожніх значень;
- успішну обробку sample CSV через ETL pipeline;
- відповідь `GET /health`;
- появу аналітики після запуску ETL через API.

## 7. Приклади скриншотів

У дипломній роботі можна додати фактичні знімки після запуску системи:

- Рисунок 3.7 – Журнал виконання ETL-процесів
- Рисунок 3.8 – Відображення агрегованих показників системи
- Рисунок 3.9 – Інформаційна панель візуалізації оброблених даних

## 8. Відповідність розділу 3 дипломної роботи

### 3.1 Загальна структура прототипу

Проєкт має модульну структуру: окремі файли для конфігурації, моделей бази даних, REST API, ETL-логіки, вебпанелі та тестів.

### 3.2 Вибір технологій

FastAPI використано для REST API, PostgreSQL - для зберігання даних, SQLAlchemy - для ORM-доступу, pandas - для ETL-обробки, Chart.js - для локальної інтерактивної візуалізації.

### 3.3 Реалізація ETL pipeline

ETL pipeline реалізовано у файлах `extractor.py`, `transformer.py`, `loader.py` і `pipeline.py`. Етап Extract читає CSV або JSON, Transform очищує і нормалізує дані, Load записує результати у PostgreSQL та оновлює аналітичні підсумки.

### 3.4 Реалізація структури бази даних

Структура бази описана в `models.py` через SQLAlchemy ORM і дублюється в `init.sql`. Таблиці `data_sources`, `raw_data`, `processed_data`, `analytics_summary`, `etl_logs` відповідають логіці збору, обробки, аналізу та аудиту даних.

### 3.5 Реалізація модуля візуалізації

Візуалізація реалізована як локальна dashboard-сторінка. Вона використовує HTML, CSS, JavaScript і Chart.js, отримує дані через REST API та оновлюється без перезавантаження сторінки.

### 3.6 Програмно-апаратне розгортання

Розгортання виконується локально: PostgreSQL працює як окрема служба, а FastAPI застосунок запускається у Python-середовищі на локальному комп'ютері.

### 3.7 Тестування системи

Тестування виконано за допомогою pytest. Перевіряються правила очищення даних, робота ETL pipeline та основні API endpoints.
