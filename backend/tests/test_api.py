import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)


class TestRootEndpoint:
    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
        assert "version" in response.json()


class TestHealthCheck:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestFilesAPI:
    def test_get_files_empty(self, client):
        response = client.get("/api/v1/files/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_file_not_found(self, client):
        response = client.get("/api/v1/files/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404


class TestCompaniesAPI:
    def test_get_companies_empty(self, client):
        response = client.get("/api/v1/companies/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_company(self, client):
        response = client.post(
            "/api/v1/companies/",
            json={
                "company_name": "Test Company",
                "company_number": "12345",
                "address": "123 Test St",
                "city": "Test City",
                "state": "TS",
                "zip_code": "12345",
                "email": "test@company.com"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["company_name"] == "Test Company"
        assert data["email"] == "test@company.com"


class TestExceptionsAPI:
    def test_get_exceptions_empty(self, client):
        response = client.get("/api/v1/exceptions/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_exceptions_filter_resolved(self, client):
        response = client.get("/api/v1/exceptions/?resolved=true")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_exceptions_filter_severity(self, client):
        response = client.get("/api/v1/exceptions/?severity=error")
        assert response.status_code == 200


class TestAuditAPI:
    def test_get_audit_logs_empty(self, client):
        response = client.get("/api/v1/audit/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_audit_stats(self, client):
        response = client.get("/api/v1/audit/stats?days=7")
        assert response.status_code == 200
        data = response.json()
        assert "total_requests" in data
        assert "avg_response_time_ms" in data


class TestSearchAPI:
    def test_search_transactions_empty(self, client):
        response = client.get("/api/v1/search/transactions")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "transactions" in data

    def test_search_files_empty(self, client):
        response = client.get("/api/v1/search/files")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "files" in data


class TestOFACAPI:
    def test_search_ofac_empty(self, client):
        response = client.post(
            "/api/v1/ofac/search",
            json={"name": "Test Name", "threshold": 80}
        )
        assert response.status_code == 200
        data = response.json()
        assert "matches" in data
        assert "total_matches" in data

    def test_get_sdn_list(self, client):
        response = client.get("/api/v1/ofac/sdn-list")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "data" in data

    def test_get_sanctioned_countries(self, client):
        response = client.get("/api/v1/ofac/sanctioned-countries")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data


class TestMiddleware:
    def test_audit_log_created(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        
        response = client.get("/api/v1/audit/")
        assert response.status_code == 200
        logs = response.json()
        health_log = [log for log in logs if "/health" in log.get("url", "")]
        assert len(health_log) >= 1


class TestFileUpload:
    def test_upload_file_validation(self, client):
        from io import BytesIO
        file_content = "A" * 94 + "\n" + "B" * 94
        files = {"file": ("test.txt", BytesIO(file_content.encode()), "text/plain")}
        
        response = client.post(
            "/api/v1/files/upload",
            files=files
        )
        assert response.status_code in [200, 422]