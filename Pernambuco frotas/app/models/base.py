from datetime import datetime, timezone


def agora():
    """Data/hora atual em UTC (sem fuso), usada em todos os registros."""
    return datetime.now(timezone.utc).replace(tzinfo=None)