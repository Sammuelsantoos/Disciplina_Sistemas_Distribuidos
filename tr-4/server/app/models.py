from typing import Literal, Optional
from pydantic import BaseModel, Field


class MatchCreate(BaseModel):
    match_id: int = Field(gt=0)
    home_team: str = Field(min_length=1)
    away_team: str = Field(min_length=1)


class MatchResponse(BaseModel):
    match_id: int
    home_team: str
    away_team: str
    home_score: int
    away_score: int


class EventCreate(BaseModel):
    event_id: int = Field(gt=0)
    event_type: Literal["GOL", "CARD", "END"]
    description: str = Field(min_length=1)
    team: Optional[str] = None
    player: Optional[str] = None


class EventResponse(BaseModel):
    event_id: int
    match_id: int
    event_type: str
    description: str
    timestamp: int
    team: Optional[str] = None
    player: Optional[str] = None


class NotificationResponse(BaseModel):
    notification_id: int
    notification_type: str
    message: str
    timestamp: int
