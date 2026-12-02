"""Implementações concretas dos repositórios OpenF1."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from f1.domain.models import (
    Driver,
    Lap,
    Meeting,
    PitStop,
    Session,
    SessionResult,
    Stint,
    Weather,
)
from f1.domain.repositories import (
    DriverRepository,
    LapRepository,
    MeetingRepository,
    PitRepository,
    SessionRepository,
    SessionResultRepository,
    StintRepository,
    WeatherRepository,
)
from f1.ingestion.http_client import HttpClient
from f1.utils.logger import get_logger

logger = get_logger(__name__)


def _parse_items(raw_list: list[dict[str, Any]], model_cls: Any) -> list[Any]:
    valid = []
    ignored = 0
    for item in raw_list:
        try:
            valid.append(model_cls.model_validate(item))
        except ValidationError:
            ignored += 1
    if ignored > 0:
        logger.warning(
            "Ignorados %d itens inválidos ao parsear para %s",
            ignored,
            model_cls.__name__,
        )
    return valid


class _BaseOpenF1Repository:
    """Base compartilhada para repositórios HTTP da OpenF1."""

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _fetch(
        self, endpoint: str, params: dict[str, Any], model_cls: Any
    ) -> list[Any]:
        raw = self._client.get(endpoint, params)
        return _parse_items(raw, model_cls)


class OpenF1MeetingRepository(_BaseOpenF1Repository, MeetingRepository):
    """Repositório de reuniões/GPs."""

    def list(self, year: int) -> list[Meeting]:
        """Lista meetings de um ano."""
        return self._fetch("meetings", {"year": year}, Meeting)


class OpenF1SessionRepository(_BaseOpenF1Repository, SessionRepository):
    """Repositório de sessões."""

    def list(self, meeting_key: int) -> list[Session]:
        """Lista sessões de um meeting."""
        return self._fetch("sessions", {"meeting_key": meeting_key}, Session)


class OpenF1DriverRepository(_BaseOpenF1Repository, DriverRepository):
    """Repositório de pilotos."""

    def list(self, session_key: int) -> list[Driver]:
        """Lista pilotos de uma sessão."""
        return self._fetch("drivers", {"session_key": session_key}, Driver)


class OpenF1LapRepository(_BaseOpenF1Repository, LapRepository):
    """Repositório de voltas."""

    def list(self, session_key: int, driver_number: int | None = None) -> list[Lap]:
        """Lista voltas de uma sessão."""
        params: dict[str, Any] = {"session_key": session_key}
        if driver_number is not None:
            params["driver_number"] = driver_number
        return self._fetch("laps", params, Lap)


class OpenF1StintRepository(_BaseOpenF1Repository, StintRepository):
    """Repositório de stints."""

    def list(self, session_key: int) -> list[Stint]:
        """Lista stints de uma sessão."""
        return self._fetch("stints", {"session_key": session_key}, Stint)


class OpenF1PitRepository(_BaseOpenF1Repository, PitRepository):
    """Repositório de pit stops."""

    def list(self, session_key: int) -> list[PitStop]:
        """Lista pit stops de uma sessão."""
        return self._fetch("pit", {"session_key": session_key}, PitStop)


class OpenF1SessionResultRepository(_BaseOpenF1Repository, SessionResultRepository):
    """Repositório de resultados da sessão."""

    def list(self, session_key: int) -> list[SessionResult]:
        """Lista resultados de uma sessão."""
        return self._fetch("position", {"session_key": session_key}, SessionResult)


class OpenF1WeatherRepository(_BaseOpenF1Repository, WeatherRepository):
    """Repositório de dados meteorológicos."""

    def list(self, session_key: int) -> list[Weather]:
        """Lista medições meteorológicas de uma sessão."""
        return self._fetch("weather", {"session_key": session_key}, Weather)
