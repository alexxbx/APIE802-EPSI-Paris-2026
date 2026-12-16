import os
import tempfile

import pytest

from schoolapi import create_app


@pytest.fixture
def app():
    # base de données temporaire pour ne pas toucher à la vraie
    db_fd, db_path = tempfile.mkstemp()

    app = create_app({
        'TESTING': True,
        'DATABASE': db_path
    })

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()
