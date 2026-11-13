"""
Red WiFi executable module runner.
Enables execution via `python -m red_wifi`.
"""

import sys
from red_wifi.cli import main

if __name__ == "__main__":
    sys.exit(main())
