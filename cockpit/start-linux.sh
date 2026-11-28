#!/bin/sh
# Mandat Cockpit starten (Linux): ./start-linux.sh
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  exec python3 server.py --open
fi
echo "Python 3 wurde nicht gefunden. Bitte über die Paketverwaltung installieren (z. B. sudo apt install python3)."
exit 1
