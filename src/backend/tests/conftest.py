import os
import tempfile
from pathlib import Path

import pytest

TEST_DIR = Path(tempfile.mkdtemp())
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DIR / 'test.db'}"
os.environ["API_KEY"] = "test-key"

from fastapi.testclient import TestClient

from database import SessionLocal
from main import app  
from models.map import DBMap


@pytest.fixture
def client():
    with SessionLocal() as db:
        db.query(DBMap).delete()
        db.commit()
    return TestClient(app)


@pytest.fixture
def new_map():
    """A tiny 3 x 2 map: -1 unknown, 0 free, 100 occupied."""
    return {
        "name": "Testkarte",
        "source": "slam_toolbox",
        "frame": "map",
        "recordedAt": "2026-12-03T10:00:00Z",
        "resolution": 0.05,
        "width": 3,
        "height": 2,
        "originX": -1.0,
        "originY": -0.5,
        "originYaw": 0.0,
        "data": [-1, 0, 100, 0, 0, 100],
    }