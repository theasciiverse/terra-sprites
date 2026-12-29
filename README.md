# Terra Sprites

> This is the [Asciiverse](https://asciiverse.sh) edition, installed with
> `av install terra-sprites` on Linux, macOS and Windows. What differs from
> Fauxpaw's original is in [PATCHES.md](PATCHES.md): a few plainer words and
> where the files are. A seed gives the same world in both.

A terminal terrarium of little creatures that live, learn and raise families on their own.

![The title screen's opening scene: a light finds a sprite in the dark, and a terrarium wakes around it](docs/clips/title.gif)

Every sprite hatches with genes from its parents, a body that runs on chemistry and a brain that learns from experience. You don't control them. You watch, and when you feel like it you reach in: pet one for something you like, zap it for something you don't, hand it a berry, or lead it somewhere else. Then see what it makes of that. Eventually it grows old and its kids carry on, each generation a bit different from the last.

Some things that can happen while you watch:

- A sprite tries to eat a thornbush and gets pricked. The log says it learned "thornbushes are bad", and it stops going near them.
- A youngster watches its mom drink and figures out that water is for when you're thirsty.
- A sprite that gets hit becomes wary of whoever hit it, but not of everyone else.
- Pet a sprite each time it kicks a ball, and it starts kicking balls more often.

![Sprite #544 tries to eat a thornbush, gets hurt and backs away, and its Brain tab stops listing the thornbush among what it's paying attention to](docs/clips/thornbush.gif)

That's sprite #544 in seed 7, with its Brain tab open on the right. Once it learns that thornbushes hurt, the thornbush drops off the list of things it's paying attention to.

## Same seed, same world

A sprite's life has plenty of luck in it, but all of that luck comes from the seed. Start seed 7, keep your hands off, and you'll see the exact same story every time, on Windows, Mac or Linux. Do one thing differently and the story branches. Your last session is always saved as a replay, so you can watch it again, or jump in partway and take it somewhere new.

Every release is held to that: six kinds of computer run seed 7 for two hours of its time, and they have to end up in exactly the same state.

## Try it

It's best in a terminal of 100×30 or more, and plays on a smaller one too, down to 60×20:

```bash
av play terra-sprites
```

From a copy of this repository, with [Rust](https://rustup.rs) 1.97.1 or newer, it's `cargo run --release --locked`. The original game's own downloads are at [Keazra/terra-sprites](https://github.com/Keazra/terra-sprites/releases).

On the title screen, pick **New world**, and then:

- Click a sprite (`☺`) to select it, and press `]` for its Brain tab: what it's paying attention to, and why.
- `space` pauses and `+` speeds up. Lives are long at 1×, so try 4×.
- `X` is Train mode: click a sprite to pet it, right-click to zap it.
- `C` is Grab mode: pick up a berry (`•`) and put it down beside a hungry sprite.
- `?` shows every key.

`terra-sprites --seed 7` goes straight into seed 7's world. The [manual](docs/manual.md) has every key and flag, saves and replays, fast-forwarding a world through dozens of generations, and making clips like the ones above.

## Make it your own

The ground, the plants and toys, a sprite's body and instincts, and how the map is drawn are all plain data files you can edit. The [data-format reference](docs/reference/README.md) explains each one, with a working example.

## Your worlds

Saves, settings and replays are in `$XDG_STATE_HOME/terra-sprites` (`~/.local/state/terra-sprites`; on Windows `%LOCALAPPDATA%\terra-sprites`). `LOG_LEVEL=info terra-sprites 2>terra-sprites.log` keeps a log of the session, and `debug` adds keys and a line a second.

## Where it's going

Milestone 1, *A Sprite Lives*, and milestone 2, *Generations*, are done, and v0.2.0 is the second's release. v0.2.1 gave the screen a new look. Next come bodies (limbs that let sprites grab, push, pull and carry things), then the terrarium turns out to be a ship, then a wilder world, and one day words. The [road map](https://claude.ai/artifact/8bcCKraEa32we24zPw4Fhe) shows every step and how far along it is, the manual's [roadmap](docs/manual.md#roadmap) has the short list, and the [designs](docs/design/) have the details.

Curious what goes on inside a sprite? [How a sprite lives](https://claude.ai/artifact/GyyEVVjN6TbKhPASDFwRmy) walks through it.

## How it's made

Fauxpaw designs the game, and [Claude Code](https://claude.com/claude-code) writes the code. It's Rust, with [ratatui](https://ratatui.rs) for the terminal.

## Licence

Free, under your choice of the [MIT licence](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE).
