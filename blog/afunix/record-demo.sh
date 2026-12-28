#!/bin/bash
# Record the AF_UNIX netcat demo in two side-by-side tmux panes.
set -euo pipefail
OUT=${1:-./afunix.cast}
T="tmux -L afdemo"
COLS=74; ROWS=22

$T kill-server 2>/dev/null || true

RC=$(mktemp)
cat > "$RC" <<'EOF'
PS1='\[\e[1;32m\]$\[\e[0m\] '
PS2='\[\e[1;32m\]>\[\e[0m\] '
export DOCKER_CLI_HINTS=false
export BASH_SILENCE_DEPRECATION_WARNING=1
clear
EOF

$T -f /dev/null new-session -d -s demo -x $COLS -y $ROWS "bash --rcfile $RC"
$T set -g status off
$T set -g pane-border-status top
$T set -g pane-border-format ' #{pane_title} '
$T set -g pane-border-style fg=colour240
$T set -g pane-active-border-style fg=colour33
$T split-window -v -l 14 -t demo "bash --rcfile $RC"
$T select-pane -t demo:0.0 -T 'Terminal 1: macOS host'
$T select-pane -t demo:0.1 -T 'Terminal 2: Linux container'
$T select-pane -t demo:0.0

asciinema rec --headless --overwrite --window-size ${COLS}x${ROWS} -i 1.5 \
  -c "tmux -L afdemo attach -t demo" "$OUT" &
REC=$!
sleep 1.5

type_in() { # pane text
  local p=$1 s=$2 i
  $T select-pane -t demo:0.$p
  for ((i=0; i<${#s}; i++)); do
    $T send-keys -t demo:0.$p -l -- "${s:i:1}"
    sleep 0.035
  done
}
enter() { $T send-keys -t demo:0.$1 Enter; }

rm -rf /tmp/afunix
type_in 0 "mkdir -p /tmp/afunix"; enter 0; sleep 0.4
type_in 0 "nc -lU /tmp/afunix/hello.sock"; enter 0; sleep 1

type_in 1 "docker run --rm -it -v /tmp/afunix:/tmp/afunix alpine sh -c '"; enter 1; sleep 0.3
type_in 1 "  apk add --no-cache netcat-openbsd &&"; enter 1; sleep 0.3
type_in 1 "  nc -U /tmp/afunix/hello.sock"; enter 1; sleep 0.3
type_in 1 "'"; enter 1

# wait for the client to connect
for _ in $(seq 60); do
  $T capture-pane -p -t demo:0.1 | grep -q '^OK:' && break
  sleep 0.5
done
sleep 1.5

type_in 1 "hello from the container!"; enter 1
sleep 2
type_in 0 "hello from the Mac :)"; enter 0
sleep 2.5
$T send-keys -t demo:0.1 C-c
sleep 1.5

$T kill-server
wait $REC || true

python3 - "$OUT" <<'PY'
import json, sys
lines = open(sys.argv[1]).read().splitlines()
out = [lines[0]]
for l in lines[1:]:
    t, k, d = json.loads(l)
    if k == 'x' or '[server exited]' in d or '\x1b[2J' in d:
        continue
    out.append(l)
open(sys.argv[1].replace('.cast', '-trim.cast'), 'w').write('\n'.join(out) + '\n')
PY
agg --font-size 16 --theme monokai --last-frame-duration 4 "${OUT%.cast}-trim.cast" "${OUT%.cast}.gif" >/dev/null 2>&1
