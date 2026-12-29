#!/usr/bin/env python3
"""Plays Terra Sprites in a tmux pane, for the catalog preview.

  python3 -I asciiverse/drive.py SOCKET SESSION
"""
import subprocess
import sys
import time

SOCKET, SESSION = sys.argv[1:3]


def tmux(*args):
    return subprocess.run(["tmux", "-L", SOCKET, *args], capture_output=True, text=True).stdout


def key(name, wait=0.0):
    tmux("send-keys", "-t", SESSION, name)
    time.sleep(wait)


def wait_for(text, seconds):
    end = time.time() + seconds
    while time.time() < end and text not in tmux("capture-pane", "-p", "-t", SESSION):
        time.sleep(0.1)


key("Tab", 1)                 # the first sprite, her body beside the map
key("T", 0.3)                 # the view follows her
key("r", 0.5)
tmux("send-keys", "-t", SESSION, "-l", "Pip")
time.sleep(0.5)
key("Enter", 0.7)
key("Space", 0.5)
for _ in range(3):            # 8x
    key("+", 0.3)
time.sleep(8)
key("]", 8)                   # her brain
key("[", 0.5)
wait_for("hatched", 25)
time.sleep(1.5)
key("k", 4.5)                 # her family
key("Escape", 0.5)
key("p", 3)                   # everybody
key("Escape", 6)
