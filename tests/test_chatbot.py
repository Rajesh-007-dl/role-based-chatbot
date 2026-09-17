import pytest
from fastapi.testclient import TestClient
import io
import os
import shutil

# Make sure to remove the old client instance and import the fixture
from tests.conftest import client, c_level_auth

# Remove the old client = TestClient(app) line as it is now handled by the fixture


# Use the client fixture directly
def test_login_success(client, c_level_auth):
    res = client.get("/login", auth=c_level_auth)
    assert res.status_code == 200
    assert "Welcome admin" in res.json()["message"]


def test_login_fail(client):
    res = client.get("/login", auth=("wrong", "pass"))
    assert res.status_code == 401


def test_create_role_c_level(client, c_level_auth):
    res = client.post(
        "/create-role", auth=c_level_auth, data={"role_name": "engineering"}
    )
    assert res.status_code == 200


def test_create_user_c_level(client, c_level_auth):
    client.post("/create-role", auth=c_level_auth, data={"role_name": "marketing"})
    res = client.post(
        "/create-user",
        auth=c_level_auth,
        data={"username": "newuser", "password": "newpass", "role": "marketing"},
    )
    assert res.status_code == 200


def test_upload_csv_doc(client, c_level_auth):
    content = b"Name,Policy\nAdmin,Compliant"
    file = io.BytesIO(content)
    client.post("/create-role", auth=c_level_auth, data={"role_name": "csvrole"})
    res = client.post(
        "/upload-docs",
        auth=c_level_auth,
        files={"file": ("test.csv", file, "text/csv")},
        data={"role": "csvrole"},
    )
    assert res.status_code == 200


def test_upload_md_doc(client, c_level_auth):
    content = b"# Engineering Policies\nFollow coding guidelines."
    file = io.BytesIO(content)
    client.post("/create-role", auth=c_level_auth, data={"role_name": "mdrole"})
    res = client.post(
        "/upload-docs",
        auth=c_level_auth,
        files={"file": ("guide.md", file, "text/markdown")},
        data={"role": "mdrole"},
    )
    assert res.status_code == 200


def test_get_roles(client, c_level_auth):
    res = client.get("/roles", auth=c_level_auth)
    assert res.status_code == 200
    assert "C-Level" in res.json()["roles"]
