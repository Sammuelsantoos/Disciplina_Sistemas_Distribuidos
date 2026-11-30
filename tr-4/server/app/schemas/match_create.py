"""Módulo de definição do esquema de criação de partida."""

from pydantic import BaseModel, Field


class MatchCreate(BaseModel):
    """Esquema de dados para a criação de uma nova partida."""

    match_id: int = Field(gt=0)
    home_team: str = Field(min_length=1)
    away_team: str = Field(min_length=1)
