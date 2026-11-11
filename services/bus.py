"""In-process topic log. A Kafka broker is not started."""

from __future__ import annotations

from services.models import Event
from services.redact import redact


class EventLog:
    def __init__(self) -> None:
        self.events: list[Event] = []

    def publish(self, topic: str, key: str, payload: dict[str, str]) -> Event:
        event = Event(
            topic=topic,
            key=key,
            payload={name: redact(value) for name, value in payload.items()},
        )
        self.events.append(event)
        return event

    def topics(self) -> list[str]:
        return [event.topic for event in self.events]
