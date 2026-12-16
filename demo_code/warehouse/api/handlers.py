from ..services.ingestion import ingest
from ..services.reporting import summary
from ..storage.repository import Repository

repo = Repository()

def receive(station, value):
    ingest(repo, station, value)
    return summary(repo)
