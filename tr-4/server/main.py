"""Módulo principal da API REST do Sistema Distribuído de Notificações Esportivas."""

from pathlib import Path

from fastapi import FastAPI, HTTPException

from .app.models import Match, MatchEvent
from .app.schemas import (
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

DATA_DIR = Path(__file__).resolve().parent / "data"
MATCHES_STORAGE_PATH = str(DATA_DIR / "matches.csv")
EVENTS_STORAGE_PATH = str(DATA_DIR / "events.csv")

match_service = MatchService(MATCHES_STORAGE_PATH)
event_service = EventService(match_service, EVENTS_STORAGE_PATH)
notification_service = NotificationService()


def match_to_dict(match: Match) -> dict:
    """Converte uma instância de Match em dicionário."""
    return {
        "match_id": match.match_id,
        "home_team": match.home_team,
        "away_team": match.away_team,
        "home_score": match.home_score,
        "away_score": match.away_score,
    }


def event_to_dict(event: MatchEvent) -> dict:
    """Converte uma instância de MatchEvent em dicionário."""
    return {
        "event_id": event.event_id,
        "match_id": event.match_id,
        "event_type": event.event_type,
        "description": event.description,
        "timestamp": event.timestamp,
        "team": getattr(event, "team", None),
        "player": getattr(event, "player", None),
    }


@app.get("/", tags=["Informação"])
def root():
    """Retorna os metadados básicos e os links principais da API."""
    return {
        "service": "Sports Notification API",
        "documentation": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Informação"])
def health():
    """Verifica e retorna o status de disponibilidade do serviço."""
    return {"status": "ok"}


@app.post("/matches", response_model=MatchResponse, status_code=201, tags=["Partidas"])
def create_match(payload: MatchCreate):
    """Cadastra uma nova partida e publica uma notificação de criação."""
    try:
        match = match_service.create(payload.match_id, payload.home_team, payload.away_team)
        notification_service.publish(
            "MATCH_CREATED",
            f"Partida {payload.match_id}: {payload.home_team} x {payload.away_team}",
        )
        return match_to_dict(match)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.get("/matches", response_model=list[MatchResponse], tags=["Partidas"])
def list_matches():
    """Lista todas as partidas cadastradas no sistema."""
    return [match_to_dict(match) for match in match_service.list()]


@app.get("/matches/{match_id}", response_model=MatchResponse, tags=["Partidas"])
def get_match(match_id: int):
    """Consulta os detalhes de uma partida específica pelo seu identificador."""
    try:
        return match_to_dict(match_service.get(match_id))
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/matches/{match_id}/score", tags=["Partidas"])
def get_score(match_id: int):
    """Retorna o placar atualizado de uma partida específica."""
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
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post(
    "/matches/{match_id}/events",
    response_model=EventResponse,
    status_code=201,
    tags=["Eventos"],
)
def register_event(match_id: int, payload: EventCreate):
    """Registra um evento em uma partida e emite a notificação correspondente."""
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
        return event_to_dict(event)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/matches/{match_id}/events", response_model=list[EventResponse], tags=["Eventos"])
def list_events(match_id: int):
    """Lista o histórico de eventos ocorridos em uma partida específica."""
    try:
        return [event_to_dict(event) for event in event_service.list_by_match(match_id)]
    except KeyError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/notifications", response_model=list[NotificationResponse], tags=["Notificações"])
def list_notifications():
    """Retorna todas as notificações emitidas pela API."""
    return notification_service.list()
