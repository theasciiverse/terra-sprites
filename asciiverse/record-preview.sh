#!/bin/sh
# Records the 100x30 catalog preview, asciiverse/terra-sprites.cast
# (hub/RECORDING.md): seed 7 after three hours of its time, where one sprite's
# egg is about to hatch; her body, her brain, her family tree and the
# population graph. asciinema records a tmux pane (own socket, no status line,
# no user config) that drive.py plays into. Needs asciinema 3 and tmux.
#   asciiverse/record-preview.sh target/release/terra-sprites [out.cast]
set -eu
binary=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here/terra-sprites.cast}
home=$(mktemp -d)
sock=avrec$$
trap 'tmux -L $sock kill-server 2>/dev/null; rm -rf "$home"' EXIT
mkdir "$home/bin" && cp "$binary" "$home/bin/terra-sprites"
cd "$home"  # nothing in the recording names a local path
export HOME="$home" XDG_STATE_HOME="$home/state" PATH="$home/bin:$PATH" \
  USER=player LOGNAME=player TERM=xterm-256color COLORTERM=truecolor LANG=C.UTF-8
terra-sprites --fast-forward 3 --seed 7 --save terrarium >/dev/null
tmux -L "$sock" -f /dev/null new-session -d -s rec -x 100 -y 30 "terra-sprites --load terrarium" \
  \; set -g status off \; set -g escape-time 0 \; set -ga terminal-overrides ",*:Tc"
(sleep 1
 python3 -I "$here/drive.py" "$sock" rec
 tmux -L "$sock" kill-server) &
drive=$!
asciinema rec --headless --overwrite -q --window-size 100x30 --idle-time-limit 2 \
  --capture-env "TERM,COLORTERM,LANG" --title "Terra Sprites" \
  --command "tmux -L $sock attach -t rec" "$home/raw.cast" || true
wait "$drive" || true
python3 -I "$here/castthin.py" "$home/raw.cast" "$out"
