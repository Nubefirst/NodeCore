from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import jwt
import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import settings
from backend.app.core.enums import UserRole
from backend.app.dependencies.database import get_db
from backend.app.main import app
from backend.app.schemas.system import (
    CPUInfo,
    DiskInfo,
    MemoryInfo,
    OSInfo,
    SystemInfoResponse,
)
from backend.app.security.dependencies import get_current_active_user
from backend.app.security.jwt import (
    create_access_token,
    create_refresh_token,
)


@pytest.fixture
def authenticated_user(monkeypatch):
    async def override_get_current_active_user():
        return SimpleNamespace(
            id=1,
            role=UserRole.USER,
            is_active=True,
        )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_active_user,
        override_get_current_active_user,
    )


@pytest.fixture
def mock_user_repository(monkeypatch):
    repository = SimpleNamespace(
        get_by_id=AsyncMock(return_value=None),
    )

    async def override_get_db():
        return Mock()

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        override_get_db,
    )

    monkeypatch.setattr(
        "backend.app.security.dependencies.UserRepository",
        lambda db: repository,
    )

    return repository


def test_get_system_info_returns_correct_response(monkeypatch, authenticated_user):
    system_info = SystemInfoResponse(
        cpu=CPUInfo(usage_percent=25.0),
        memory=MemoryInfo(
            total=16_000_000_000,
            used=8_000_000_000,
            usage_percent=50.0,
        ),
        disk=DiskInfo(
            total=500_000_000_000,
            used=100_000_000_000,
            usage_percent=20.0,
        ),
        hostname="nodecore-test",
        os=OSInfo(
            system="Linux",
            release="6.8.0",
        ),
        uptime=6000,
    )

    mock_service = Mock(return_value=system_info)

    monkeypatch.setattr(
        "backend.app.api.v1.system.SystemService.get_system_info",
        mock_service,
    )

    with TestClient(app) as client:
        monkeypatch.setattr(
            app.state.cpu_collector,
            "get_usage",
            lambda: 25.0,
        )

        response = client.get("/api/v1/system/info")

    assert response.status_code == 200

    mock_service.assert_called_once_with(25.0)

    data = response.json()
    assert data["cpu"]["usage_percent"] == 25.0

    assert data["memory"]["total"] == 16_000_000_000
    assert data["memory"]["used"] == 8_000_000_000
    assert data["memory"]["usage_percent"] == 50.0

    assert data["disk"]["total"] == 500_000_000_000
    assert data["disk"]["used"] == 100_000_000_000
    assert data["disk"]["usage_percent"] == 20.0

    assert data["hostname"] == "nodecore-test"
    assert data["os"]["system"] == "Linux"
    assert data["os"]["release"] == "6.8.0"
    assert data["uptime"] == 6000


def test_get_system_info_cpu_not_initialized(monkeypatch, authenticated_user):
    with TestClient(app) as client:
        monkeypatch.setattr(
            app.state.cpu_collector,
            "get_usage",
            lambda: None,
        )

        response = client.get("/api/v1/system/info")

    assert response.status_code == 503
    assert response.json()["detail"] == "CPU metrics are not initialized"


def test_get_system_info_without_token():
    with TestClient(app) as client:
        response = client.get("/api/v1/system/info")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_get_system_info_invalid_token():
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info", headers={"Authorization": "Bearer not-a-real-token"}
        )
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"
        assert response.json()["detail"] == "Invalid token"


def test_get_system_info_refresh_token(mock_user_repository):
    token = create_refresh_token({"sub": "1"})

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token type"
    mock_user_repository.get_by_id.assert_not_called()


def test_get_system_info_expired_token(mock_user_repository):
    token = jwt.encode(
        {"sub": "1", "type": "access", "exp": 0},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token expired"
    mock_user_repository.get_by_id.assert_not_called()


def test_get_system_info_user_not_found(mock_user_repository):
    token = create_access_token({"sub": "999"})

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "User not found"
    mock_user_repository.get_by_id.assert_awaited_once_with(999)


def test_get_system_info_inactive_user(mock_user_repository):
    mock_user_repository.get_by_id.return_value = SimpleNamespace(
        id=1,
        role=UserRole.USER,
        is_active=False,
    )

    token = create_access_token({"sub": "1"})

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 401
    assert response.json()["detail"] == "Inactive user"


@pytest.mark.parametrize("role", [UserRole.USER, UserRole.ADMIN])
def test_get_system_info_active_user(mock_user_repository, role):
    mock_user_repository.get_by_id.return_value = SimpleNamespace(
        id=1,
        role=role,
        is_active=True,
    )

    token = create_access_token({"sub": "1"})

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/system/info",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 200
    assert "cpu" in response.json()
