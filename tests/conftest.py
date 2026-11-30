import os
import tempfile
from pathlib import Path
os.environ['DATABASE_URL'] = 'sqlite:///' + str(Path(tempfile.mkdtemp(prefix='shramsaathi-tests-')) / 'test.db')
os.environ['SARVAM_API_KEY'] = ''
os.environ['GEMINI_API_KEY'] = ''
from fastapi.testclient import TestClient
import pytest
from backend.app.main import app

@pytest.fixture
def client():
    with TestClient(app) as c:
        assert c.post('/api/demo/reset',json={'confirmed':True}).status_code == 200
        yield c
