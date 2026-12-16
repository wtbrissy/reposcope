from ..storage.repository import Repository

def average(repo: Repository):
    rows = repo.all()
    return sum(x.value for x in rows) / len(rows) if rows else 0
