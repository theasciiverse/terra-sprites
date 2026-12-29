//! Session log to stderr, off unless `LOG_LEVEL` is `info` or `debug`
//! (Asciiverse, PATCHES.md): `LOG_LEVEL=debug terra-sprites
//! 2>terra-sprites.log`. `info` has the worlds, the saves and what the event
//! log says, `debug` adds every key and click and a snapshot a second.

use std::io::Write;
use std::sync::OnceLock;
use std::time::{SystemTime, UNIX_EPOCH};

/// Whether `info` lines, or `debug` ones, are written.
pub fn enabled(debug: bool) -> bool {
    static LEVEL: OnceLock<u8> = OnceLock::new();
    let level = *LEVEL.get_or_init(|| match std::env::var("LOG_LEVEL").as_deref() {
        Ok("info") => 1,
        Ok("debug" | "trace") => 2,
        _ => 0,
    });
    level > u8::from(debug)
}

/// Writes `text` if the level asks for it, as `<seconds> <kind> <text>`.
fn write(debug: bool, kind: &str, text: impl FnOnce() -> String) {
    if !enabled(debug) {
        return;
    }
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default();
    // A closed stderr must not stop the game.
    let _ = writeln!(
        std::io::stderr(),
        "{}.{:03} {kind} {}",
        now.as_secs(),
        now.subsec_millis(),
        text()
    );
}

pub fn info(kind: &str, text: impl FnOnce() -> String) {
    write(false, kind, text);
}

pub fn debug(kind: &str, text: impl FnOnce() -> String) {
    write(true, kind, text);
}
