__APP_NAME__ is a FastAPI REST API for tracking products. It uses Pydantic v2, Python's sqlite3, Uvicorn and Swagger UI. The default process runs without a watcher.

### One-time setup

Use Python 3.10+ with SQLite 3.35+, venv and pip. On Linux Mint, install python3-venv if ensurepip is missing. Install runtime and test dependencies in this project.

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
~~~

### Start the server

~~~sh
__RUN__
~~~

No activation is needed. The default address is __URL__. If port __PORT__ is busy, append **--port 8001**. Use the virtual environment above if imports fail.

### Development commands

| Command | Purpose |
| --- | --- |
| __RUN__ --reload | Optional restart on code changes |
| .venv/bin/python database.py migrate | Create the SQLite file and apply pending migrations |
| .venv/bin/python database.py seed | Migrate and insert Sample Product if absent |
| .venv/bin/python -m unittest -v | Run FastAPI tests with temporary databases |

### Project structure

- main.py creates the app and manages startup. Uvicorn handles graceful shutdown.
- products/ contains routes.py (handlers), schemas.py, service.py, models.py and repository.py.
- config.py loads settings. middleware.py and responses.py handle logging and responses.
- database.py runs migrations/ and optional seeding. data/ holds the local database.
- documentation.py provides OpenAPI examples. test_main.py exercises the API.

__API__
