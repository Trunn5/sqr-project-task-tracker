### Step 1: Initialize Project & Environment
1.  **Initialize Project:** Run `poetry init --no-interaction` in the root directory.
2.  **Install Runtime Dependencies:** Run `poetry add fastapi uvicorn sqlalchemy pydantic streamlit`.
3.  **Install Development Dependencies:** Run `poetry add --group dev pytest pytest-cov flake8 mypy bandit radon locust httpx pre-commit`.
4.  **Create Directory Structure:**
    *   Create `/src` directory for application code.
    *   Create `/tests` directory for pytest.
    *   Create `__init__.py` in both directories.
5.  **Configure Pre-Commit Gate (Local):**
    *   Create a `.pre-commit-config.yaml` file in the root directory.
    *   Configure local hooks for `flake8`, `mypy`, and `bandit` to block commits if they report any errors or vulnerabilities.
    *   Run `poetry run pre-commit install` to activate the local gate.

### Step 2: Database Models & Initial CI Pipeline (Static Analysis)
1.  **Create Database Configuration (`src/database.py`):**
    *   Initialize SQLAlchemy with SQLite engine (`sqlite:///./sql_app.db`).
    *   Configure `sessionmaker` and declarative base.
    *   Write a `get_db` dependency framework for FastAPI.
2.  **Create ORM Models & Schemas (`src/models.py`, `src/schemas.py`):**
    *   Define a `Task` model (id, title, description, status, priority).
    *   Define Pydantic schemas (`TaskBase`, `TaskCreate`, `TaskUpdate`, `TaskResponse`).
3.  **Initialize CI Pipeline (`.github/workflows/ci.yml`):**
    *   Create the workflow file triggered on `push` and `pull_request` to `main`.
    *   Add base setup steps: install poetry, `poetry install`.
    *   **Add Static Analysis Steps:** Now that code exists, add execution steps for `poetry run flake8 src/`, `poetry run mypy src/ --strict`, and `poetry run bandit -r src/ -ll`.

### Step 3: Backend API Implementation & CI Complexity Gate
1.  **Create Main App (`src/main.py`):**
    *   Initialize `FastAPI()` instance. Include metadata for OpenAPI autogeneration.
    *   Add Base metadata creation `models.Base.metadata.create_all(bind=engine)` on startup.
2.  **Implement CRUD Endpoints:**
    *   `POST /tasks/`, `GET /tasks/`, `GET /tasks/{task_id}`, `PUT /tasks/{task_id}`, `DELETE /tasks/{task_id}`.
    *   Enforce strictly type-hinted and small functions.
3.  **Update CI Pipeline (Add Maintainability Checks):**
    *   Append command: `poetry run radon cc -a -nc src/` (Fail build if CC >= 10).
    *   Append custom bash step for Maintainability Index: Execute `poetry run radon mi -s src/`, parse the output, and exit 1 if the average score drops below 70.

### Step 4: Frontend UI Implementation
1.  **Create Streamlit App (`src/app.py`):**
    *   Use `requests` or `httpx` to interface with the FastAPI endpoints (`http://localhost:8000`).
    *   **Implement Read/List View:** Fetch and display tasks in a table or list.
    *   **Implement Create View:** Add a sidebar or form with input fields yielding a POST request.
    *   **Implement Update/Delete Controls:** Add buttons next to tasks to trigger PUT/DELETE requests.

### Step 5: Automated Testing & CI Coverage Gate
1.  **Setup Test Environment (`tests/conftest.py`):**
    *   Configure an in-memory SQLite database (`sqlite:///:memory:`) for isolated tests.
    *   Override FastAPI `get_db` dependency and initialize `TestClient(app)`.
2.  **Write Tests (`tests/test_api.py`):**
    *   Write CRUD tests (empty DB, POST, GET, PUT, DELETE, 404 handling).
3.  **Update CI Pipeline (Add Testing Checks):**
    *   Now that tests exist, append the test execution command to `ci.yml`:
    *   `poetry run pytest --cov=src --cov-fail-under=70`.

### Step 6: Performance Testing Setup
1.  **Create Load Test (`locustfile.py`):**
    *   Define an `HttpUser` class.
    *   Define tasks: Fetch all tasks (weight 3), fetch specific task (weight 2), create task (weight 1).
    *   Ensure configuration is ready to measure P95 response times (must be <200ms locally).

### Step 7: Final Quality Gate Execution & Remediation
1.  Run validation commands locally to ensure all Quality Gates pass before final push:
    *   `poetry run flake8 src/` -> Fix linting errors.
    *   `poetry run mypy src/ --strict` -> Fix type hint errors.
    *   `poetry run bandit -r src/` -> Remove vulnerabilities.
    *   `poetry run pytest --cov=src` -> Add missing tests if coverage is < 70%.
    *   `poetry run radon cc -a -s src/` -> Refactor any function with CC >= 10.
    *   `poetry run radon mi -s src/` -> Refactor to keep average MI >= 70.

### Step 8: Documentation
1.  **`README.md`:**
    *   Must contain *exactly* these expected headings:
        *   `## Project description` (Explain the Task & Issue tracker stack)
        *   `## Installation instructions` (Git clone, poetry install)
        *   `## Run instructions` (uvicorn src.main:app, streamlit run src/app.py)
        *   `## Test instructions` (pytest, locust, radon, flake8 commands)
        *   `## API usage description` (Link to `/docs` and describe basic CRUD operations).
