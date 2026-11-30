"""Módulo de gerenciamento e publicação de notificações da aplicação."""

import threading
import time


class NotificationService:
    """Objeto distribuído que registra notificações produzidas pela API."""

    def __init__(self):
        """Inicializa a lista de notificações e o lock de concorrência."""
        self._notifications = []
        self._lock = threading.RLock()

    def publish(self, notification_type: str, message: str) -> dict:
        """Cria, armazena e retorna uma nova notificação."""
        with self._lock:
            notification = {
                "notification_id": len(self._notifications) + 1,
                "notification_type": notification_type.upper(),
                "message": message,
                "timestamp": int(time.time()),
            }
            self._notifications.append(notification)
            return notification

    def list(self) -> list:
        """Retorna todas as notificações ordenadas da mais recente para a mais antiga."""
        with self._lock:
            return list(reversed(self._notifications))
