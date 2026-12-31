from pathlib import Path

import yaml
from pydantic import BaseModel

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


class ModelConfig(BaseModel):
    provider: str
    model_id: str
    input_price_per_million: float
    output_price_per_million: float


class Team(BaseModel):
    name: str
    api_key_sha256: str
    allowed_models: list[str]


class Settings(BaseModel):
    models: dict[str, ModelConfig]
    teams: list[Team]


def load_settings(config_dir: Path = CONFIG_DIR) -> Settings:
    models = yaml.safe_load((config_dir / "models.yaml").read_text())
    teams = yaml.safe_load((config_dir / "teams.yaml").read_text())
    return Settings(**models, **teams)