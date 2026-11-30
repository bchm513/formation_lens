#!/bin/sh
# Start Formation Lens on macOS / Linux: ./start.sh
cd "$(dirname "$0")" && (python3 start.py "$@" || python start.py "$@")
