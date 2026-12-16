from .repository import store


def save_event(event):
    return store(event)
