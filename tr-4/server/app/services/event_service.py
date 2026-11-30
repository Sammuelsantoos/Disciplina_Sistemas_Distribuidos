"""Módulo de gerenciamento e persistência de eventos usando streams CSV."""

import os
import threading
from typing import Dict, List, Optional

from ..models import CardEvent, GoalEvent, MatchEvent
from ..streams import MatchEventInputStream, MatchEventOutputStream
from .match_service import MatchService


class EventService:
    """Objeto distribuído responsável pelo histórico e persistência de eventos."""

    VALID_EVENT_TYPES = {"GOL", "CARD", "END"}

    def __init__(self, match_service: MatchService, storage_path: str):
        """Inicializa o serviço de eventos, o lock e carrega o histórico CSV."""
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
        """Valida, cria o evento especializado, atualiza o placar e salva no CSV."""
        with self._lock:
            self._match_service.get(match_id)
            if event_id in self._event_ids:
                raise ValueError(f"Evento {event_id} já está cadastrado.")

            normalized_type = event_type.upper()
            if normalized_type not in self.VALID_EVENT_TYPES:
                raise ValueError("Tipo de evento inválido. Use: GOL, CARD ou END.")

            clean_desc = description.strip()
            if normalized_type == "GOL":
                if not team or not team.strip():
                    raise ValueError("Informe o time que marcou o gol.")
                self._match_service.add_goal(match_id, team)

            event = self._factory_event(
                event_id=event_id,
                match_id=match_id,
                event_type=normalized_type,
                description=clean_desc,
                team=team.strip() if team else None,
                player=player.strip() if player else None,
            )

            self._events.setdefault(match_id, []).append(event)
            self._event_ids.add(event_id)
            self._append_to_csv(event)
            return event

    def list_by_match(self, match_id: int) -> List[MatchEvent]:
        """Retorna a lista de eventos registrados de uma partida."""
        with self._lock:
            self._match_service.get(match_id)
            return list(self._events.get(match_id, []))

    def _load(self) -> None:
        """Lê todos os eventos do arquivo CSV usando MatchEventInputStream."""
        if not os.path.exists(self._storage_path):
            return
        try:
            with open(self._storage_path, "r", encoding="utf-8") as file:
                stream = MatchEventInputStream(source_stream=file)
                for event in stream.read_all():
                    self._events.setdefault(event.match_id, []).append(event)
                    self._event_ids.add(event.event_id)
        except (OSError, ValueError, TypeError):
            return

    def _append_to_csv(self, event: MatchEvent) -> None:
        """Grava o novo evento no final do arquivo CSV usando MatchEventOutputStream."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, "a", encoding="utf-8") as file:
            stream = MatchEventOutputStream(
                destination_stream=file, event_array=[event], count=1
            )
            stream.write_all()

    @staticmethod
    def _factory_event(
        event_id: int,
        match_id: int,
        event_type: str,
        description: str,
        team: Optional[str] = None,
        player: Optional[str] = None,
    ) -> MatchEvent:
        """Instancia a subclasse específica de acordo com o tipo do evento."""
        if event_type == "GOL":
            return GoalEvent(
                event_id=event_id,
                match_id=match_id,
                team=team or "Desconhecido",
                description=description,
            )
        if event_type == "CARD":
            return CardEvent(
                event_id=event_id,
                match_id=match_id,
                player=player or "Jogador Desconhecido",
                description=description,
            )
        return MatchEvent(
            event_id=event_id,
            match_id=match_id,
            event_type=event_type,
            description=description,
        )
