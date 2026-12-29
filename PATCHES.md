# Changes from upstream

This is the Asciiverse packaging of
[Terra Sprites](https://github.com/Keazra/terra-sprites) by Fauxpaw, a
terminal terrarium in Rust (MIT or Apache-2.0, `LICENSE-MIT` and
`LICENSE-APACHE`). Upstream is the `upstream` remote; this build is `main` at
19eeb84 (October 28, 2026), which is v0.2.1. The `asciiverse` branch carries
the changes below, one commit each, so that updates merge easily. The
simulation is upstream's: the same seed gives the same world. After two hours
of seed 7 the saved state is the same in every value but one name (first
point), and `asciiverse/play-check.py` compares each release with a table made
by upstream's own build.

## Code

- **Plainer words** (`data/`, `themes/`, `crates/terra-sim/src/registry.rs`,
  `crates/terra-sim/src/physiology.rs`, `crates/terra-tui/src/inspector/`,
  tests and `docs/reference/`): children watch this too. The drive "arousal"
  is "nesting", the hormone "receptivity" is "fondness", "Mating with" is
  "Pairing with", "Breeding alone" is "Nesting alone", and the verbs in genome
  files are `Pair` and `NestAlone`. Rules and numbers are the same.
  `asciiverse/reword.py` does the data, themes, reference pages and test
  names: run it again after a merge. Upstream's genome files and packs still
  load where only the verbs and the hormone differ; a genome that names
  "arousal" doesn't. A save carries its own pack, so one from upstream loads
  and keeps upstream's words.
- **Test for the words** (`crates/terra-tui/tests/plain_words.rs`, new): fails
  if an old word is in the data, a theme, a text in the program, any inspector
  tab, the help, the lists, an exported genome or a fast-forward's tables.
- **State folder** (`crates/terra-tui/src/files.rs`, `docs/`): saves, settings,
  replays, genomes, themes and presets are in `$XDG_STATE_HOME/terra-sprites`
  (default `~/.local/state/terra-sprites`; Windows
  `%LOCALAPPDATA%\terra-sprites`) instead of the data folder. Nothing is
  copied from the old place.
- **Session log** (`crates/terra-tui/src/log.rs`, new; `main.rs`,
  `app/events.rs`): `LOG_LEVEL=info terra-sprites 2>terra-sprites.log` has the
  world's events; `debug` adds keys and a line a second on where the game is.

## Packaging

- Upstream's workflows, their files in `.github`, and `.claude/settings.json`
  (which switches on a pre-push hook) are removed on this branch.
- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux
  (static), macOS and Windows, on x86-64 and ARM64, plus SHA256SUMS, on a
  `*-av.*` tag.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/seed-7-2h-population.csv` (new):
  hub's smoke test, the same world on every machine, and a short play.
- `asciiverse/record-preview.sh`, `asciiverse/drive.py`,
  `asciiverse/castthin.py` (new): the catalog preview.
- `asciiverse/terra-sprites.toml`, `.md`, `.cast` (new): the catalog manifest,
  store page and preview.
- `README.md`, `docs/manual.md`: how to install this edition and where its
  files are.
- `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` (new or replaced): notes.
