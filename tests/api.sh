#!/bin/sh
# Starts the three variants of the REST API as in deploy/compose.yaml and tests them.
trap 'kill $(cat /tmp/apache2.pid) $python $nodejs' EXIT
apache2 -f /etc/apache2/elixir.conf
python3 -m uvicorn ElixirFM.api:app --port 8000 --log-level warning & python=$!
node /usr/local/share/nodejs/src/index.ts & nodejs=$!
python3 "$(dirname "$0")/api.py" "$(dirname "$0")/README.ipynb" \
    http://127.0.0.1:8080/elixir/perl http://127.0.0.1:8000 http://127.0.0.1:3030
