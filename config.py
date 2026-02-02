import os
import sys

# SDR Config
FREQUENCY = '144.39M'
SAMPLE_RATE = '22050'

# App Config
MAX_PACKETS = 100
MOCK_MODE = os.environ.get('MOCK_MODE', 'false').lower() == 'true'
USE_IMPERIAL = True # Set to False for Meters/KMH

def dprint(msg):
    """Debug print with flush"""
    print(msg)
    sys.stdout.flush()
