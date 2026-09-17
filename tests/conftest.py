import pytest
from starlette.testclient import TestClient
import sqlite3
import os
import duckdb

from app.main import (
    app,
    setup_db,
    create_default_user,
    get_sqlite_conn,
    DUCKDB_DIR,
    DUCKDB_PATH,
)


@pytest.fixture(scope="session")
def db_session_and_client():
    # Setup: Create a temporary database for the session
    temp_db_path = "test_roles_docs.db"
    temp_duckdb_path = str(DUCKDB_PATH).replace(".duckdb", "_test.duckdb")

    # Override the database path in the application to use the temporary file
    app.dependency_overrides[get_sqlite_conn] = lambda: sqlite3.connect(temp_db_path)

    # Initialize a new, empty database
    conn = get_sqlite_conn()
    conn.close()

    # Initialize DuckDB for tests
    duck_conn = duckdb.connect(temp_duckdb_path)
    duck_conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tables_metadata (
            table_name TEXT,
            role TEXT
        )
    """
    )
    duck_conn.close()

    # Pass the temporary database paths to the app
    app.state.TEST_DB_PATH = temp_db_path
    app.state.TEST_DUCKDB_PATH = temp_duckdb_path

    # Run the initial setup functions
    setup_db()
    create_default_user()

    # Create the test client
    with TestClient(app) as client:
        yield client

    # Teardown: Close all connections and remove the temporary database file
    app.dependency_overrides = {}
    if os.path.exists(temp_db_path):
        os.remove(temp_db_path)
    if os.path.exists(temp_duckdb_path):
        os.remove(temp_duckdb_path)


@pytest.fixture
def client(db_session_and_client):
    yield db_session_and_client


@pytest.fixture
def c_level_auth():
    return ("admin", "admin123")
