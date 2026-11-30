"""Módulo de gerenciamento do estado e placar das partidas."""

import threading
from typing import Dict, List


class Match:
    """Representa uma partida e o seu placar atual."""

    def __init__(self, match_id: int, home_team: str, away_team: str):
        """Inicializa uma partida com placar zerado."""
        self.match_id = match_id
        self.home_team = home_team
        self.away_team = away_team
        self.home_score = 0
        self.away_score = 0

    def as_dict(self) -> dict:
        """Retorna os dados e o placar da partida em formato de dicionário."""
        return {
            "match_id": self.match_id,
            "home_team": self.home_team,
            "away_team": self.away_team,
            "home_score": self.home_score,
            "away_score": self.away_score,
        }


class MatchService:
    """Objeto distribuído responsável pelo estado das partidas."""

    def __init__(self):
        """Inicializa o repositório em memória e o lock de concorrência."""
        self._matches: Dict[int, Match] = {}
        self._lock = threading.RLock()

    def create(self, match_id: int, home_team: str, away_team: str) -> Match:
        """Valida e cadastra uma nova partida."""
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
        """Incrementa o placar do time informado na partida especificada."""
        with self._lock:
            match = self.get(match_id)
            normalized = team.strip().casefold()
            if normalized == match.home_team.casefold():
                match.home_score += 1
            elif normalized == match.away_team.casefold():
                match.away_score += 1
            else:
                raise ValueError(f"O time '{team}' não participa da partida {match_id}.")
            return match
