import os
from datetime import UTC, datetime

import pytest

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://user:password@localhost/agendaflow")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("FRONTEND_URL", "https://example.test")

from app.services.availability import SAO_PAULO, to_sao_paulo


def test_to_sao_paulo_converts_an_aware_datetime() -> None:
    value = to_sao_paulo(datetime(2026, 9, 5, 15, 0, tzinfo=UTC))

    assert value.tzinfo == SAO_PAULO
    assert value.hour == 12


def test_to_sao_paulo_rejects_naive_datetime() -> None:
    with pytest.raises(ValueError, match="fuso horario"):
        to_sao_paulo(datetime(2026, 9, 5, 12, 0))