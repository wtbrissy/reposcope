def validate(event):
    return isinstance(event, dict) and "id" in event
