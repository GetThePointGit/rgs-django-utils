"""Tests voor het filter op infrastructuurruis (``rgs_django_utils.sentry_infra``)."""

import pytest

from rgs_django_utils.observability import before_send
from rgs_django_utils.sentry_infra import BROKER, DATABASE, filter_infra_ruis, is_herverbind_melding, verbindingssoort


def _log_event(logger, tekst, formatted=None):
    return {"logger": logger, "logentry": {"message": tekst, "formatted": formatted}}


def _exc_event(*waarden):
    return {"exception": {"values": [{"module": m, "type": t, "value": v} for m, t, v in waarden]}}


@pytest.mark.parametrize(
    "logger, tekst",
    [
        ("celery.worker.consumer.consumer", "consumer: Cannot connect to %s: %s.\n%s\n"),
        ("celery.beat", "beat: Connection error: %s. Trying again in %s seconds..."),
        ("flower.events", "Failed to capture events: '%s', trying again in %s seconds."),
    ],
)
def test_herverbind_melding_valt_weg(logger, tekst):
    event = _log_event(logger, tekst)
    assert is_herverbind_melding(event)
    assert filter_infra_ruis(event) is None
    assert before_send(event, {}) is None


def test_herverbind_melding_herkend_aan_de_ingevulde_tekst():
    event = _log_event("celery.beat", None, "beat: Connection error: [Errno 111] Connection refused.")
    assert filter_infra_ruis(event) is None


@pytest.mark.parametrize(
    "logger, tekst",
    [
        ("celery.beat", "Message Error: %s\n%s"),
        ("celery.worker.consumer.consumer", "Received unregistered task of type %s."),
        ("core.tasks", "consumer: Cannot connect to de bron"),
        (None, "consumer: Cannot connect to"),
    ],
)
def test_andere_melding_van_dezelfde_logger_blijft(logger, tekst):
    event = _log_event(logger, tekst)
    assert filter_infra_ruis(event) is event
    assert "fingerprint" not in event


@pytest.mark.parametrize(
    "module, soort, tekst",
    [
        (
            "django.db.utils",
            "OperationalError",
            'connection failed: connection to server at "10.32.13.130", port 5432 failed: Connection refused',
        ),
        ("psycopg", "OperationalError", "[Errno -3] Temporary failure in name resolution"),
        (
            "psycopg.errors",
            "OperationalError",
            "failed to resolve host 'app-rw': [Errno -2] Name or service not known",
        ),
        ("psycopg.errors", "ConnectionTimeout", "connection timeout expired"),
        (
            "django.db.utils",
            "OperationalError",
            'connection failed: connection to server at "10.0.0.1", port 5432 failed: FATAL:  the database system is shutting down',
        ),
    ],
)
def test_databaseverbinding_wordt_gegroepeerd(module, soort, tekst):
    event = filter_infra_ruis(_exc_event((module, soort, tekst)))
    assert event["fingerprint"] == ["infra-verbinding", DATABASE]
    assert event["tags"] == {"infra_verbinding": DATABASE}
    assert event["level"] == "warning"


@pytest.mark.parametrize(
    "module, soort, tekst",
    [
        ("kombu.exceptions", "OperationalError", "[Errno 111] Connection refused"),
        ("celery.beat", "SchedulingError", "Couldn't apply scheduled task scan: [Errno 111] Connection refused"),
        (
            "celery.beat",
            "SchedulingError",
            "Couldn't apply scheduled task scan: [Errno -3] Temporary failure in name resolution",
        ),
        (
            "amqp.exceptions",
            "ConnectionForced",
            "CONNECTION_FORCED - broker forced connection closure with reason 'shutdown'",
        ),
    ],
)
def test_brokerverbinding_wordt_gegroepeerd(module, soort, tekst):
    event = filter_infra_ruis(_exc_event((module, soort, tekst)))
    assert event["fingerprint"] == ["infra-verbinding", BROKER]


def test_verbindingsfout_onder_een_andere_fout_telt_mee():
    event = _exc_event(
        ("core.fouten", "TaakMislukt", "taak 12 mislukt"),
        ("psycopg", "OperationalError", "connection failed: Connection refused"),
    )
    assert verbindingssoort(event) == DATABASE


@pytest.mark.parametrize(
    "module, soort, tekst",
    [
        ("django.db.utils", "OperationalError", "deadlock detected"),
        ("django.db.utils", "OperationalError", 'could not connect to server "production_server"'),
        ("django.db.utils", "ProgrammingError", "connection failed"),
        ("celery.beat", "SchedulingError", "Couldn't apply scheduled task scan: unexpected keyword argument"),
        ("core.koppeling", "OperationalError", "connection failed: Connection refused"),
        (None, "ConnectionResetError", "[Errno 104] Connection reset by peer"),
    ],
)
def test_andere_fout_blijft_ongemoeid(module, soort, tekst):
    event = _exc_event((module, soort, tekst))
    assert filter_infra_ruis(event) is event
    assert "fingerprint" not in event
    assert "level" not in event


def test_tags_als_lijst_worden_aangevuld():
    event = _exc_event(("psycopg", "OperationalError", "connection failed: x"))
    event["tags"] = [["omgeving", "prod"]]
    assert filter_infra_ruis(event)["tags"] == [["omgeving", "prod"], ["infra_verbinding", DATABASE]]


@pytest.mark.parametrize(
    "event", [{}, {"exception": None}, {"exception": {"values": [None, "x"]}}, {"logentry": None}]
)
def test_onvolledig_event_valt_niet_om(event):
    assert filter_infra_ruis(event) is event
