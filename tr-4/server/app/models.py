"""Módulo de definição dos esquemas de entrada e saída da API utilizando Pydantic."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class MatchCreate(BaseModel):
    """Esquema de dados para a criação de uma nova partida."""

    match_id: int = Field(gt=0)
    home_team: str = Field(min_length=1)
    away_team: str = Field(min_length=1)


class MatchResponse(BaseModel):
    """Esquema de resposta com os dados e o placar de uma partida."""

    match_id: int
    home_team: str
    away_team: str
    home_score: int
    away_score: int


class EventCreate(BaseModel):
    """Esquema de dados para o registro de um novo evento em uma partida."""

    event_id: int = Field(gt=0)
    event_type: Literal["GOL", "CARD", "END"]
    description: str = Field(min_length=1)
    team: Optional[str] = None
    player: Optional[str] = None


class EventResponse(BaseModel):
    """Esquema de resposta com os detalhes de um evento registrado."""

    event_id: int
    match_id: int
    event_type: str
    description: str
    timestamp: int
    team: Optional[str] = None
    player: Optional[str] = None


class NotificationResponse(BaseModel):
    """Esquema de resposta representando uma notificação emitida pela API."""

    notification_id: int
    notification_type: str
    message: str
    timestamp: int
