"""Módulo de gerenciamento do estado e placar das partidas com persistência CSV."""

import os
import threading
from typing import Dict, List

from ..models import Match


class MatchService:
    """Objeto distribuído responsável pelo estado das partidas."""

    def __init__(self, storage_path: str):
        """Inicializa o repositório em memória, o lock de concorrência e carrega o CSV."""
        self._storage_path = storage_path
        self._matches: Dict[int, Match] = {}
        self._lock = threading.RLock()
        self._load()

    def create(self, match_id: int, home_team: str, away_team: str) -> Match:
        """Valida, cadastra e persiste uma nova partida."""
        home_team = home_team.strip()
        away_team = away_team.strip()
        if not home_team or not away_team:
            raise ValueError("Os nomes dos times são obrigatórios.")
        if home_team.casefold() == away_team.casefold():
            raise ValueError("Os times mandante e visitante devem ser diferentes.")
        with self._lock:
            if match_id in self._matches:
                raise ValueError(f"Partida {match_id} já está cadastrada.")
            match = Match(match_id, home_team, away_team)
            self._matches[match_id] = match
            self._save()
            return match

    def list(self) -> List[Match]:
        """Retorna todas as partidas cadastradas."""
        with self._lock:
            return list(self._matches.values())

    def get(self, match_id: int) -> Match:
        """Busca e retorna uma partida pelo seu identificador."""
        with self._lock:
            match = self._matches.get(match_id)
            if match is None:
                raise KeyError(f"Partida {match_id} não encontrada.")
            return match

    def add_goal(self, match_id: int, team: str) -> Match:
        """Incrementa o placar do time informado e atualiza o CSV."""
        with self._lock:
            match = self.get(match_id)
            normalized = team.strip().casefold()
            if normalized == match.home_team.casefold():
                match.home_score += 1
            elif normalized == match.away_team.casefold():
                match.away_score += 1
            else:
                raise ValueError(f"O time '{team}' não participa da partida {match_id}.")
            self._save()
            return match

    def _load(self) -> None:
        """Carrega as partidas salvas no arquivo CSV para a memória."""
        if not os.path.exists(self._storage_path):
            return
        with open(self._storage_path, "r", encoding="utf-8") as file:
            for line in file:
                match = Match.from_csv_line(line)
                if match is not None:
                    self._matches[match.match_id] = match

    def _save(self) -> None:
        """Persiste todas as partidas em memória no arquivo CSV."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, "w", encoding="utf-8") as file:
            for match in self._matches.values():
                file.write(match.to_csv_line())
