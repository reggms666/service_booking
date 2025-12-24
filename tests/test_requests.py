import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from app.main import app
from app.database import Base, get_db
from app.models import ServiceType
import asyncio

# Test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestingSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_create_request():
    async with AsyncClient(app=app, base_url="http://test") as client:
        request_data = {
            "client_name": "John Doe",
            "client_phone": "+1234567890",
            "service_type": "manicure",
            "description": "Test request",
            "scheduled_date": (datetime.now() + timedelta(days=1)).isoformat()
        }

        response = await client.post("/api/requests", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["client_name"] == "John Doe"
        assert data["service_type"] == "manicure"
        assert "id" in data


@pytest.mark.asyncio
async def test_get_requests():
    async with AsyncClient(app=app, base_url="http://test") as client:
        request_data = {
            "client_name": "Jane Doe",
            "client_phone": "+9876543210",
            "service_type": "hairdresser",
            "scheduled_date": (datetime.now() + timedelta(days=2)).isoformat()
        }

        await client.post("/api/requests", json=request_data)

        response = await client.get("/api/requests")

        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert data[0]["client_name"] == "Jane Doe"


@pytest.mark.asyncio
async def test_reschedule_request():
    async with AsyncClient(app=app, base_url="http://test") as client:
        request_data = {
            "client_name": "Test User",
            "client_phone": "+1111111111",
            "service_type": "tiling",
            "scheduled_date": (datetime.now() + timedelta(days=3)).isoformat()
        }

        create_response = await client.post("/api/requests", json=request_data)
        request_id = create_response.json()["id"]

        new_date = (datetime.now() + timedelta(days=5)).isoformat()
        reschedule_data = {"new_date": new_date}

        response = await client.patch(
            f"/api/requests/{request_id}/reschedule",
            json=reschedule_data
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == request_id