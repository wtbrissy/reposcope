from .service import save_event


def create_event(payload):
    return save_event(payload)
