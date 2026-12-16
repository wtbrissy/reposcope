from .api.handlers import receive

def run():
    return receive("NORTH", 21.5)
