from .models import Reading

def valid(reading: Reading):
    return bool(reading.station) and -1000 <= reading.value <= 1000
