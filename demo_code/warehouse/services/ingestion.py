from ..domain.models import Reading
from ..domain.validation import valid
from ..storage.repository import Repository

def ingest(repo: Repository, station, value):
    reading = Reading(station, value)
    if valid(reading):
        repo.save(reading)
