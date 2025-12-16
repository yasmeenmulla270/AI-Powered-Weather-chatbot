
from datetime import datetime

def get_system_time() -> str:
    """Get current system (local machine) date & time."""
    now = datetime.now()
    print( f"Current system time: {now.strftime('%Y-%m-%d %H:%M:%S')}")

get_system_time()
