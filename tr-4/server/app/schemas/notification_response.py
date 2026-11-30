"""Módulo de definição do esquema de resposta de notificação."""

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    """Esquema de resposta representando uma notificação emitida pela API."""

    notification_id: int
    notification_type: str
    message: str
    timestamp: int
