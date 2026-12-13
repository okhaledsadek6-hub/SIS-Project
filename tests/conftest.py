import os
import tempfile

import pytest

from sis import create_app
from sis.models import db
from sis.seed import seed


@pytest.fixture()
def app():
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    app = create_app({"DATABASE": path, "TESTING": True, "TESTING_NO_CSRF": True})
    with app.app_context():
        db.init_db()
        seed()
    yield app
    os.close(fd)
    os.unlink(path)


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, username, password):
    return client.post("/login", data={"username": username, "password": password}, follow_redirects=True)


@pytest.fixture()
def admin(client):
    login(client, "admin", "admin123")
    return client


@pytest.fixture()
def instructor(client):
    login(client, "dr.heba", "teach123")
    return client


@pytest.fixture()
def student(client):
    login(client, "ahmed", "student123")
    return client
