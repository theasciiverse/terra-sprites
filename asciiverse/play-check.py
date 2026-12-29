"""Plays Terra Sprites on any system, for the smoke workflow: the same world
as upstream's game from seed 7, then the title screen, a new world, the
inspector, a save, leaving, and loading the save again. Fails when something
is not what it should be.

    python play-check.py PATH/TO/terra-sprites
    (pip install pyte ptyprocess; on Windows pyte pywinpty)
"""
import hashlib
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time

import pyte

# Seed 7 after two hours, saved; a new one after each upstream merge that
# changes the simulation (seed-7-2h-population.csv comes from upstream's build).
SAVE = "d280bfbce5612ea1e30aa46fc8325ef8d47540570828322a121d08a77930cc9b"
WINDOWS = sys.platform == "win32"
sys.stdout.reconfigure(line_buffering=True)
program = os.path.abspath(sys.argv[1])
here = pathlib.Path(__file__).resolve().parent
home = tempfile.mkdtemp()
state = pathlib.Path(home, "state", "terra-sprites")
env = {k: v for k, v in os.environ.items()
       if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX", "NO_COLOR"))}
env.update(HOME=home, USERPROFILE=home, LOCALAPPDATA=os.path.join(home, "local"),
           XDG_STATE_HOME=os.path.join(home, "state"), TERM="xterm-256color",
           COLORTERM="truecolor", LANG="C.UTF-8")


class Game:
    def __init__(self, *args, cols=100, rows=30):
        self.log = os.path.join(home, "terra-sprites.log")
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.rest = ""
        self.lock = threading.Lock()
        command = [program, *args]
        run = dict(env, LOG_LEVEL="debug")
        if WINDOWS:
            from winpty import PtyProcess
            script = os.path.join(home, "play.cmd")
            with open(script, "w") as file:
                file.write(f"@{subprocess.list2cmdline(command)} 2>\"{self.log}\"\n@exit %errorlevel%\n")
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", script], dimensions=(rows, cols), env=run)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, *command],
                dimensions=(rows, cols), env=run)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            text = self.rest + text
            cut = text.rfind("\x1b")
            self.rest = ""
            if cut >= 0 and not re.match(r"\x1b\[[0-9;<>?]*[a-zA-Z]", text[cut:]):
                text, self.rest = text[:cut], text[cut:]
            with self.lock:
                self.stream.feed(re.sub(r"\x1b\[[<>?][0-9;]*u", "", text))

    def text(self):
        with self.lock:
            return "\n".join(self.screen.display)

    def wait(self, what, seen, seconds=40):
        end = time.time() + seconds
        while time.time() < end:
            if seen(self.text()):
                print(f"ok       {what}")
                return
            time.sleep(0.1)
        print(self.text())
        print("".join(open(self.log, encoding="utf-8", errors="replace").readlines()[-20:]))
        sys.exit(f"FAILED   {what}")

    def key(self, text):
        self.pty.write(text)

    def leaves(self):
        end = time.time() + 30
        while self.pty.isalive():
            if time.time() > end:
                sys.exit("FAILED   it does not leave")
            time.sleep(0.1)
        assert not self.pty.exitstatus, self.pty.exitstatus
        print("ok       it leaves")


print("--- seed 7, two hours of the world's time without a screen")
subprocess.run([program, "--fast-forward", "2", "--seed", "7", "--save", "two-hours"],
               env=dict(env, XDG_STATE_HOME=os.path.join(home, "other")),
               check=True, timeout=600, stdout=subprocess.DEVNULL)
made = (pathlib.Path(home, "other", "terra-sprites", "saves") / "two-hours-population.csv").read_text(encoding="utf-8")
want = (here / "seed-7-2h-population.csv").read_text(encoding="utf-8")
assert made.split() == want.split(), made
print("ok       the same world as upstream's game")
save = hashlib.sha256((pathlib.Path(home, "other", "terra-sprites", "saves") / "two-hours.tspr").read_bytes())
assert save.hexdigest() == SAVE, save.hexdigest()
print("ok       the same save, byte for byte, as on every other machine")

print("--- a new world at 100x30")
game = Game()
game.wait("the title screen", lambda t: "New world" in t)
time.sleep(1)
game.key("1")
game.wait("the New world box", lambda t: "Seed" in t and "Preset" in t)
game.key("\r")
game.wait("a world", lambda t: "sprites 30" in t and "Events" in t)
game.key("\t")
game.wait("a sprite's body", lambda t: "nesting" in t and "stamina" in t)
game.key("]")
game.wait("its brain", lambda t: "ATTENTION" in t)
game.key("k")
game.wait("its family", lambda t: "Family tree" in t)
game.key("\x1b")
game.wait("the map", lambda t: "ATTENTION" in t)
game.key("\x1b[15~")
game.wait("a save", lambda t: "saved just now" in t)
assert (state / "saves" / "quicksave.tspr").is_file()
game.key("\x03")
game.leaves()
assert (state / "last_session.replay").is_file()

print("--- the save again, at 60x20")
game = Game("--load", "quicksave", cols=60, rows=20)
game.wait("the world, paused", lambda t: "||" in t)
game.key(" ")
game.wait("the world, running", lambda t: "► 1x" in t)
game.key("i")
game.wait("the inspector", lambda t: "Body" in t)
game.key("\x03")
game.leaves()
print("all right")
