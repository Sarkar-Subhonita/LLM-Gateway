import hashlib

from fastapi import Request

from app.config import Team


class GatewayError(Exception):
    def __init__(self, status: int, message: str, code: str):
        self.status, self.message, self.code = status, message, code


def current_team(request: Request) -> Team:
    header = request.headers.get("authorization", "")
    scheme, _, key = header.partition(" ")
    if scheme.lower() != "bearer" or not key:
        raise GatewayError(401, "Missing API key", "invalid_api_key")

    key_hash = hashlib.sha256(key.encode()).hexdigest()

    for team in request.app.state.settings.teams:
        if team.api_key_sha256 == key_hash:
            return team

    raise GatewayError(401, "Invalid API key", "invalid_api_key")