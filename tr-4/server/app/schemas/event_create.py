"""Módulo de definição do esquema de criação de evento."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    """Esquema de dados para o registro de um novo evento em uma partida."""

    event_id: int = Field(gt=0)
    event_type: Literal["GOL", "CARD", "END"]
    description: str = Field(min_length=1)
    team: Optional[str] = None
    player: Optional[str] = None
