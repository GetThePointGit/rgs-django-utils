"""Infrastructuurruis uit Sentry-events filteren en groeperen.

Bij een node-vervanging of een database-switchover is de database of de
broker even weg. Elke pod meldt dat dan op zijn eigen manier: de herverbind-lus
van celery logt elke paar seconden een ERROR, en elke request, taak en
health-probe die een verbinding vraagt geeft een eigen exception. Sentry maakt
daar tientallen issues van, die de echte fouten bedelven.

Dit bestand doet twee dingen met zo'n event:

- een melding van een herverbind-lus (celery-worker, beat, flower) valt weg:
  de lus herstelt zichzelf en de melding zegt niets wat de exception hieronder
  niet ook zegt;
- een verbindingsfout naar de database of de broker blijft, maar krijgt een
  vaste fingerprint, zodat alle varianten in één issue per soort landen. Een
  storing die aanhoudt blijft dus zichtbaar, als één issue dat oploopt.

Het bestand heeft bewust geen imports buiten de standaardbibliotheek en kent
Django niet, zodat een app zonder deze lib het ongewijzigd kan overnemen.
"""

import re

#: Loggers van de herverbind-lussen en het begin van hun melding.
HERVERBIND_MELDINGEN = {
    "celery.worker.consumer.consumer": ("consumer: Cannot connect to",),
    "celery.beat": ("beat: Connection error",),
    "flower.events": ("Failed to capture events",),
}

#: Soort verbinding, als tag ``infra_verbinding`` en in de fingerprint.
DATABASE = "database"
BROKER = "broker"

_DB_MODULES = ("psycopg", "django.db")
_DB_TYPES = {"OperationalError", "InterfaceError", "ConnectionTimeout"}
_DB_TEKST = re.compile(
    r"connection failed"
    r"|failed to resolve host"
    r"|Temporary failure in name resolution"
    r"|Name or service not known"
    r"|connection timeout expired"
    r"|the database system is (shutting down|starting up|in recovery mode)"
    r"|server closed the connection unexpectedly"
    r"|terminating connection due to administrator command"
    r"|the connection is (lost|closed)",
    re.IGNORECASE,
)

_BROKER_MODULES = ("kombu", "amqp", "celery")
_BROKER_TEKST = re.compile(
    r"\[Errno (111|104|-2|-3)\]"
    r"|Connection refused"
    r"|Connection reset by peer"
    r"|Temporary failure in name resolution"
    r"|Name or service not known"
    r"|CONNECTION_FORCED",
    re.IGNORECASE,
)


def _logtekst(event):
    """Geef de tekst van een log-event, of een lege string."""
    logentry = event.get("logentry") or {}
    return str(logentry.get("formatted") or logentry.get("message") or event.get("message") or "")


def is_herverbind_melding(event):
    """Zeg of het event een melding van een herverbind-lus is.

    Parameters
    ----------
    event : dict
        Het kandidaat-event.

    Returns
    -------
    bool
        ``True`` als de logger een herverbind-lus is en de melding met de
        bekende tekst begint. Andere meldingen van dezelfde logger (een taak
        die niet ingepland kan worden om een andere reden) tellen niet mee.
    """
    beginnen = HERVERBIND_MELDINGEN.get(event.get("logger") or "")
    if not beginnen:
        return False
    return _logtekst(event).lstrip().startswith(beginnen)


def verbindingssoort(event):
    """Bepaal of het event een verbindingsfout naar database of broker is.

    Parameters
    ----------
    event : dict
        Het kandidaat-event.

    Returns
    -------
    str or None
        :data:`DATABASE`, :data:`BROKER` of ``None``. Er wordt naar elke
        exception in de keten gekeken: een verbindingsfout zit vaak onder een
        fout van het framework.

    Notes
    -----
    Een fout van een foreign server (``could not connect to server "x"``) is
    geen verbindingsfout in deze zin: die zegt iets over een koppeling, niet
    over de eigen database.
    """
    waarden = ((event.get("exception") or {}).get("values")) or []
    for waarde in waarden:
        if not isinstance(waarde, dict):
            continue
        module = str(waarde.get("module") or "")
        soort = str(waarde.get("type") or "")
        tekst = str(waarde.get("value") or "")
        if module.startswith(_DB_MODULES) and soort in _DB_TYPES and _DB_TEKST.search(tekst):
            return DATABASE
        if module.startswith(_BROKER_MODULES) and _BROKER_TEKST.search(tekst):
            return BROKER
    return None


def filter_infra_ruis(event):
    """Laat herverbind-meldingen vallen en groepeer verbindingsfouten.

    Parameters
    ----------
    event : dict
        Het kandidaat-event, zoals ``before_send`` het krijgt.

    Returns
    -------
    dict or None
        ``None`` voor een melding van een herverbind-lus. Anders het event;
        bij een verbindingsfout met de fingerprint
        ``["infra-verbinding", <soort>]``, de tag ``infra_verbinding`` en het
        niveau ``warning``.
    """
    if is_herverbind_melding(event):
        return None
    soort = verbindingssoort(event)
    if soort:
        event["fingerprint"] = ["infra-verbinding", soort]
        event.setdefault("tags", {})
        if isinstance(event["tags"], dict):
            event["tags"]["infra_verbinding"] = soort
        else:
            event["tags"].append(["infra_verbinding", soort])
        event["level"] = "warning"
    return event
