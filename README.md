# Task Tracker

## Project description

a task and issue tracker built with FastAPI, SQLAlchemy, and Streamlit
the backend exposes a REST API for CRUD operations on tasks
the frontend provides an interactive web interface for managing tasks

## Installation instructions

clone the repository and install dependencies with Poetry

```
git clone git@github.com:Trunn5/sqr-project-task-tracker.git
cd sqr-project-task-tracker
poetry install
```

## Run instructions

start the API server

```
poetry run uvicorn src.main:app --reload
```

start the Streamlit frontend in a separate terminal

```
poetry run streamlit run src/app.py
```

## Test instructions

run the test suite with coverage

```
poetry run pytest --cov=src --cov-fail-under=70
```

run static analysis and code quality checks

```
poetry run flake8 src/
poetry run mypy src/ --strict
poetry run bandit -r src/ -ll
poetry run radon cc -a -nc src/
poetry run radon mi -s src/
```

run load tests with Locust (start the API server first)

```
poetry run locust -f tests/performance/locustfile.py
```

### Quality Gates

| Check | Result |
| ----- | ------ |
| pytest coverage | 95.18% (threshold: 70%) |
| flake8 | passed |
| mypy --strict | no issues found |
| bandit -ll| no issues identified |
| radon cc | A (avg 2.37) |
| radon mi | A among all files (loest 42.81) |

### Performance Results

local load test results (10 users, 1 minute duration):

| Metric | Value |
| ------ | ----- |
| Requests per second | 41.94 RPS |
| P95 response time | 110 ms |
| Average response time | 54.13 ms |

all endpoints meet the P95 < 200ms requirement - [results](tests/performance/artifacts/ten-users-one-minute.png)

## API usage description

the API is available at `http://localhost:8000`
interactive documentation is generated at `/docs`

| Method | Endpoint           | Description       |
| ------ | ------------------ | ----------------- |
| POST   | `/tasks/`          | create a new task |
| GET    | `/tasks/`          | list all tasks    |
| GET    | `/tasks/{task_id}` | get a task by ID  |
| PUT    | `/tasks/{task_id}` | update a task     |
| DELETE | `/tasks/{task_id}` | delete a task     |

each task has the following fields: id, title, description, status, and priority
