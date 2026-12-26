#!/bin/sh
# Mac, Linux and Android (Termux)
cd "$(dirname "$0")" || exit 1
for py in python3 python; do
  if "$py" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then exec "$py" src/hookdna "$@"; fi
done
echo "HookDNA needs Python 3.9 or newer: https://www.python.org/downloads/"
exit 1
