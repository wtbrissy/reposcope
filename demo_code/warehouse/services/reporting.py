from .analytics import average
from ..storage.repository import Repository

def summary(repo: Repository):
    return {"average": average(repo), "records": len(repo.all())}
