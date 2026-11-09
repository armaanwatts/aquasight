#!/bin/zsh
# AquaSight Stage 2 — developer/local demonstration only.
set -e
cd "$(dirname "$0")"
if [[ -f "$HOME/aquasight-venv/bin/activate" ]]; then
  source "$HOME/aquasight-venv/bin/activate"
else
  if command -v python3.13 >/dev/null 2>&1; then
    python3.13 -m venv "$HOME/aquasight-venv"
  else
    python3 -m venv "$HOME/aquasight-venv"
  fi
  source "$HOME/aquasight-venv/bin/activate"
fi
python -m pip install -r requirements.txt
if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
  printf 'Another AquaSight server is already using port 8000.\n' >&2
  printf 'Stop it first with Control+C in its Terminal window, then try again.\n' >&2
  exit 1
fi
printf '\nAquaSight is starting. The citizen home will open in your browser.\n'
printf 'Keep this Terminal window open; press Control+C to stop AquaSight.\n\n'
python run.py &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT INT TERM
for i in {1..45}; do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    open http://127.0.0.1:8000/citizen
    wait "$SERVER_PID"
    exit $?
  fi
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    wait "$SERVER_PID"
    exit $?
  fi
  sleep 1
done
printf 'Server did not become ready. Check the error above.\n' >&2
exit 1
