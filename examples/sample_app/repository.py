from .validation import validate


def store(event):
    return event if validate(event) else None
