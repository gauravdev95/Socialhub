import os, sys
os.environ.setdefault("TOKEN_ENCRYPTION_KEY", "MDEyMzQ1Njc4OTAxMjM0NTY3ODkwMTIzNDU2Nzg5MDE=")  # test-only key, 32 bytes b64
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
TEST_DB = "sqlite:///./test_socialhub.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(bind=engine)
@pytest.fixture(autouse=True)
def _db():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    def override():
        db = TestingSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db] = override
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
@pytest.fixture
def client(): return TestClient(app)
@pytest.fixture
def auth_headers(client):
    client.post("/api/auth/register", json={"email": "test@example.com", "password": "Password123", "display_name": "Test"})
    r = client.post("/api/auth/login", json={"email": "test@example.com", "password": "Password123"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
