from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.auth import GatewayError, current_team
from app.config import load_settings


def make_app() -> FastAPI:
    app = FastAPI()
    app.state.settings = load_settings()

    @app.exception_handler(GatewayError)
    async def handle(_, exc: GatewayError):
        return JSONResponse({"error": exc.message}, status_code=exc.status)

    @app.get("/whoami")
    def whoami(team=Depends(current_team)):
        return {"team": team.name}

    return app


client = TestClient(make_app())


def test_config_loads():
    settings = load_settings()
    assert "mock" in settings.models
    assert {t.name for t in settings.teams} == {"alpha", "beta"}


def test_missing_key():
    assert client.get("/whoami").status_code == 401


def test_wrong_key():
    r = client.get("/whoami", headers={"Authorization": "Bearer nope"})
    assert r.status_code == 401


def test_valid_key():
    r = client.get("/whoami", headers={"Authorization": "Bearer sk-alpha-dev"})
    assert r.json() == {"team": "alpha"}