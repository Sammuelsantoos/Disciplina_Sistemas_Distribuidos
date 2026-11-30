"""Módulo de definição do esquema de resposta de partida."""

from pydantic import BaseModel


class MatchResponse(BaseModel):
    """Esquema de resposta com os dados e o placar de uma partida."""

    match_id: int
    home_team: str
    away_team: str
    home_score: int
    away_score: int
