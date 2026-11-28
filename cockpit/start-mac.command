#!/bin/bash
# Mandat Cockpit starten (macOS). Doppelklick im Finder genügt.
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  python3 server.py --open
else
  echo "Python 3 wurde nicht gefunden."
  echo "Installieren über https://www.python.org/downloads/ oder im Terminal: xcode-select --install"
  read -r -p "Enter zum Schließen …"
fi
