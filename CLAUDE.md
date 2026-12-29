# Terra Sprites (Asciiverse packaging)

Fauxpaw's terminal terrarium (Rust, Ratatui, MIT or Apache-2.0), packaged for
the Asciiverse catalog (id `terra-sprites`, kind `game`, genre `simulation`).
Not our code: keep our changes small and separate, and list every one in
PATCHES.md. `AGENTS.md` and `docs/agents/` are upstream's: good on how the
code is built, but their process (hooks, pull requests, reviews) isn't ours.

- `upstream` is github.com/Keazra/terra-sprites (branch `main`, tags `v*`,
  which we never push); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/terra-sprites. Don't switch on `.githooks`.
- Needs Rust 1.97.1. On rover: `RUSTC=/usr/bin/rustc-1.97 cargo-1.97 ...`.
- Build: `cargo build --release --locked -p terra-tui`; test:
  `cargo test --workspace --locked` (over ten minutes).
- After a merge: `python3 -I asciiverse/reword.py`, then
  `UPDATE_SNAPSHOTS=1 cargo test -p terra-tui --test snapshots`, look at the
  diff, and run the `plain_words` test. Read new texts for the family rule.
- The same seed must give the same world as upstream. If the merge changes the
  simulation, make `asciiverse/seed-7-2h-population.csv` again with a build of
  upstream's (`--fast-forward 2 --seed 7`), and the save's hash in
  `asciiverse/play-check.py` with ours.
- Release: tag `v<version>+<date of upstream's last commit>-av.<n>`, push it.
- State is in `$XDG_STATE_HOME/terra-sprites`. Scripted runs set a scratch
  `HOME` and `XDG_STATE_HOME` in the same command.
- `--fast-forward 3 --seed 7 --save NAME` makes a grown world in 45 seconds.
- Preview: `asciiverse/record-preview.sh target/release/terra-sprites`.
- Our page and README don't name the commercial game that inspired it.
- Catalog drafts: `asciiverse/terra-sprites.toml` and `.md`, copied to hub.
