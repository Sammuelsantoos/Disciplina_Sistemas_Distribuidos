"""Módulo de gerenciamento e persistência do histórico de eventos de partidas."""

import json
import os
import threading
import time
from typing import Dict, List, Optional

from .match_service import MatchService


class MatchEvent:
    """Representa um evento ocorrido durante uma partida."""

    def __init__(
        self,
        event_id: int,
        match_id: int,
        event_type: str,
        description: str,
        timestamp: Optional[int] = None,
        team: Optional[str] = None,
        player: Optional[str] = None,
    ):
        """Inicializa uma instância de evento de partida."""
        self.event_id = event_id
        self.match_id = match_id
        self.event_type = event_type
        self.description = description
        self.timestamp = timestamp or int(time.time())
        self.team = team
        self.player = player

    def as_dict(self) -> dict:
        """Retorna os atributos do evento em formato de dicionário."""
        return {
            "event_id": self.event_id,
            "match_id": self.match_id,
            "event_type": self.event_type,
            "description": self.description,
            "timestamp": self.timestamp,
            "team": self.team,
            "player": self.player,
        }


class EventService:
    """Objeto distribuído responsável pelo histórico e persistência de eventos."""

    def __init__(self, match_service: MatchService, storage_path: str):
        """Inicializa o serviço de eventos e carrega os registros salvos."""
        self._match_service = match_service
        self._storage_path = storage_path
        self._events: Dict[int, List[MatchEvent]] = {}
        self._event_ids = set()
        self._lock = threading.RLock()
        self._load()

    def register(
        self,
        event_id: int,
        match_id: int,
        event_type: str,
        description: str,
        team: Optional[str] = None,
        player: Optional[str] = None,
    ) -> MatchEvent:
        """Valida, registra e persiste um novo evento em uma partida."""
        with self._lock:
            if event_id in self._event_ids:
                raise ValueError(f"Evento {event_id} já está cadastrado.")
            normalized_type = event_type.upper()
            if normalized_type not in {"GOL", "CARD", "END"}:
                raise ValueError("Tipo de evento inválido. Use: GOL, CARD ou END.")
            if normalized_type == "GOL":
                if not team:
                    raise ValueError("Informe o time que marcou o gol.")
                self._match_service.add_goal(match_id, team)

            event = MatchEvent(
                event_id,
                match_id,
                normalized_type,
                description.strip(),
                team=team.strip() if team else None,
                player=player.strip() if player else None,
            )
            self._events.setdefault(match_id, []).append(event)
            self._event_ids.add(event_id)
            self._save()
            return event

    def list_by_match(self, match_id: int) -> List[MatchEvent]:
        """Retorna a lista de eventos registrados de uma partida."""
        with self._lock:
            self._match_service.get(match_id)
            return list(self._events.get(match_id, []))

    def _load(self) -> None:
        """Carrega os eventos persistidos em arquivo JSON para a memória."""
        if not os.path.exists(self._storage_path):
            return
        try:
            with open(self._storage_path, "r", encoding="utf-8") as file:
                records = json.load(file)
            for record in records:
                event = MatchEvent(**record)
                self._events.setdefault(event.match_id, []).append(event)
                self._event_ids.add(event.event_id)
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return

    def _save(self) -> None:
        """Salva os eventos da memória no arquivo JSON de armazenamento."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        records = [event.as_dict() for events in self._events.values() for event in events]
        with open(self._storage_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
