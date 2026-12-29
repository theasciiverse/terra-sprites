//! Asciiverse's plainer words for breeding (PATCHES.md): nothing the game
//! shows, logs or writes to a file uses the old ones. After an upstream
//! merge, `asciiverse/reword.py` rewords the data; the words in `src/` are
//! changed by hand.

mod common;
use common::{SCREEN, WorldBuilder, app_in, at, keen, lines, open, render_on, select, tree_of};

use std::path::Path;

use ratatui::layout::Size;
use terra_sim::{DataPack, EntityId, Mode, World, WorldConfig};
use terra_tui::app::{App, Tab};
use terra_tui::fast_forward::{self, FastForward};
use terra_tui::input::Action;
use terra_tui::theme::Theme;

/// Parts of words never shown.
const PARTS: [&str; 5] = ["arous", "receptiv", "breedalone", "breed_alone", "father"];
/// Whole words never shown.
const WORDS: [&str; 5] = ["mate", "mates", "mated", "mating", "bred"];
/// Parts of words that only the data's field names have: `breeding: (`.
const ON_SCREEN: [&str; 1] = ["breed"];

/// The old word in `text`, if there is one.
fn old_word(text: &str, parts: &[&'static str]) -> Option<&'static str> {
    let text = text.to_lowercase();
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric() && c != '\'')
        .collect();
    let part = PARTS.iter().chain(parts).find(|&&part| text.contains(part));
    let word = WORDS.iter().find(|word| words.contains(word));
    part.or(word).copied()
}

fn check(what: &str, text: &str, parts: &[&'static str]) {
    for line in text.lines() {
        if let Some(word) = old_word(line, parts) {
            panic!("{word:?} in {what}: {line}");
        }
    }
}

/// Checks the screen as `app` draws it, on `size`.
fn check_screen(what: &str, app: &App, world: &World, size: Size) {
    let rows = lines(&render_on(app, world, size));
    check(what, &rows.join("\n"), &ON_SCREEN);
}

#[test]
fn the_data_and_the_themes_say_nothing_of_the_old_words() {
    // Their comments too: a save holds the pack's files whole.
    for &(file, text) in DataPack::builtin_sources() {
        check(file, text, &[]);
    }
    let themes = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../themes");
    for theme in std::fs::read_dir(themes).expect("the themes") {
        let path = theme.expect("a theme").path();
        let text = std::fs::read_to_string(&path).expect("readable");
        check(&path.display().to_string(), &text, &ON_SCREEN);
    }
}

#[test]
fn no_text_in_the_program_has_the_old_words() {
    fn sources(folder: &Path, found: &mut Vec<std::path::PathBuf>) {
        for entry in std::fs::read_dir(folder).expect("a folder") {
            let path = entry.expect("an entry").path();
            if path.is_dir() {
                sources(&path, found);
            } else if path.file_name().is_some_and(|name| name != "tests.rs") {
                found.push(path);
            }
        }
    }
    let mut found = Vec::new();
    sources(
        &Path::new(env!("CARGO_MANIFEST_DIR")).join("src"),
        &mut found,
    );
    assert!(found.len() > 30, "{found:?}");
    for path in found {
        let text = std::fs::read_to_string(&path).expect("readable");
        for line in text.lines() {
            let code = line.trim_start();
            if code.starts_with("//") {
                continue;
            }
            // What's between quotes, roughly: every other piece.
            for quoted in code.split('"').skip(1).step_by(2) {
                check(&path.display().to_string(), quoted, &ON_SCREEN);
            }
        }
    }
}

#[test]
fn no_screen_shows_the_old_words() {
    // A grown pair that has an egg, and a female that nests alone, watched
    // from their first tick, on every tab with room for all of it.
    let tall = Size::new(100, 700);
    let mut world = WorldBuilder::grass(12, 6)
        .genes(&[
            (at(1, 1), &keen(true)),
            (at(2, 1), &keen(false)),
            (at(9, 4), common::LAYS_ALONE),
        ])
        .starters(&[at(1, 5), at(4, 5)])
        .seed(7)
        .build();
    let ids: Vec<EntityId> = world.sprites().map(|sprite| sprite.id()).collect();
    let mut app = app_in(&world, Theme::cp437());
    let mut exported = String::new();
    for round in 0..40 {
        for &id in &ids {
            if world.sprite(id).is_none() {
                continue;
            }
            select(&mut app, &world, id);
            check_screen("the Body tab", &app, &world, SCREEN);
            if round % 10 > 0 {
                continue;
            }
            for tab in Tab::ALL {
                open(&mut app, &world, tab);
                check_screen(tab.label(), &app, &world, tall);
                app.apply(Action::ToggleDetail, &world);
                check_screen(tab.label(), &app, &world, tall);
                app.apply(Action::ToggleDetail, &world);
            }
            open(&mut app, &world, Tab::Body);
            let genome = world.sprite(id).expect("alive").genome();
            exported += &genome.to_ron(world.data());
        }
        let events = world.step();
        app.record(&events, &world);
    }
    assert!(exported.contains("Pair") && exported.contains("NestAlone"));
    assert!(exported.contains("nesting") && exported.contains("fondness"));
    check("a saved genome", &exported, &ON_SCREEN);
    tree_of(&mut app, &world, ids[0]);
    check_screen("the family tree", &app, &world, tall);
    for (what, action) in [
        ("the sprite list", Action::SpriteList),
        ("the population graph", Action::Population),
    ] {
        let mut app = app_in(&world, Theme::cp437());
        app.apply(action, &world);
        check_screen(what, &app, &world, tall);
    }
    let mut app = app_in(&world, Theme::cp437());
    app.apply(Action::Help, &world);
    for _ in 0..5 {
        check_screen("the help", &app, &world, tall);
        app.apply(Action::Scroll { dx: 1, dy: 0 }, &world);
    }
}

#[test]
fn a_fast_forward_s_tables_have_none_of_the_old_words() {
    let data = DataPack::builtin().expect("the built-in pack");
    let config = WorldConfig::builtin(&data);
    let world = World::new_in(config, data, 7, Mode::Lab);
    let mut run = FastForward::new(world, 1);
    while run.world().tick() < 200 {
        run.advance(100);
    }
    let genes = run.genes().clone();
    let world = run.into_world();
    let tables = fast_forward::tables("seed-7", &world, &genes);
    assert!(tables[1].1.contains("nesting"), "{}", tables[1].1);
    for (name, table) in tables {
        check(&name, &table, &ON_SCREEN);
    }
}
