from pathlib import Path

from fastapi import FastAPI, HTTPException

from .app.models import (
    EventCreate,
    EventResponse,
    MatchCreate,
    MatchResponse,
    NotificationResponse,
)
from .app.services.event_service import EventService
from .app.services.match_service import MatchService
from .app.services.notification_service import NotificationService


app = FastAPI(
    title="Sistema Distribuído de Notificações Esportivas",
    description="API REST que reimplementa o Trabalho 2 sem sockets ou RMI.",
    version="1.0.0",
)

match_service = MatchService()
storage_path = str(Path(__file__).resolve().parent / "data" / "events.json")
event_service = EventService(match_service, storage_path)
notification_service = NotificationService()


def model_to_dict(model):
    return model.model_dump() if hasattr(model, "model_dump") else model.dict()


@app.get("/", tags=["Informação"])
def root():
    return {
        "service": "Sports Notification API",
        "documentation": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Informação"])
def health():
    return {"status": "ok"}


@app.post("/matches", response_model=MatchResponse, status_code=201, tags=["Partidas"])
def create_match(payload: MatchCreate):
    try:
        match = match_service.create(payload.match_id, payload.home_team, payload.away_team)
        notification_service.publish("MATCH_CREATED", f"Partida {payload.match_id}: {payload.home_team} x {payload.away_team}")
        return match.as_dict()
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@app.get("/matches", response_model=list[MatchResponse], tags=["Partidas"])
def list_matches():
    return [match.as_dict() for match in match_service.list()]


@app.get("/matches/{match_id}", response_model=MatchResponse, tags=["Partidas"])
def get_match(match_id: int):
    try:
        return match_service.get(match_id).as_dict()
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/matches/{match_id}/score", tags=["Partidas"])
def get_score(match_id: int):
    try:
        match = match_service.get(match_id)
        return {
            "match_id": match.match_id,
            "home_team": match.home_team,
            "home_score": match.home_score,
            "away_team": match.away_team,
            "away_score": match.away_score,
        }
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.post("/matches/{match_id}/events", response_model=EventResponse, status_code=201, tags=["Eventos"])
def register_event(match_id: int, payload: EventCreate):
    try:
        event = event_service.register(
            event_id=payload.event_id,
            match_id=match_id,
            event_type=payload.event_type,
            description=payload.description,
            team=payload.team,
            player=payload.player,
        )
        notification_service.publish(
            event.event_type,
            f"Partida {match_id}: {event.description}",
        )
        return event.as_dict()
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/matches/{match_id}/events", response_model=list[EventResponse], tags=["Eventos"])
def list_events(match_id: int):
    try:
        return [event.as_dict() for event in event_service.list_by_match(match_id)]
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/notifications", response_model=list[NotificationResponse], tags=["Notificações"])
def list_notifications():
    return notification_service.list()
