"""Ports (interfaces) that decouple core services from external AI and embedding adapters."""

from typing import Protocol

from app.domain import Completion


class ChatModel(Protocol):
    name: str

    def complete(self, system: str, user: str) -> Completion: ...


class Embedder(Protocol):
    name: str
    min_similarity: float

    def embed(self, texts: list[str], kind: str) -> list[list[float]]: ...
