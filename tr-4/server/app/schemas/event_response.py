"""Módulo de definição do esquema de resposta de evento."""

from typing import Optional
from pydantic import BaseModel


class EventResponse(BaseModel):
    """Esquema de resposta com os detalhes de um evento registrado."""

    event_id: int
    match_id: int
    event_type: str
    description: str
    timestamp: int
    team: Optional[str] = None
    player: Optional[str] = None
