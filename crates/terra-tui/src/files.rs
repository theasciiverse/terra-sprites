//! Where the game keeps its files on the player's machine (design §6.7).

use std::ffi::OsString;
use std::path::{Path, PathBuf};

use terra_sim::DataPack;

/// The game's folder, in the state folder (Asciiverse, PATCHES.md):
/// `$XDG_STATE_HOME` if set, else `%LOCALAPPDATA%` on Windows and
/// `~/.local/state` elsewhere. `None` if the environment names none of them.
pub fn data_folder() -> Option<PathBuf> {
    data_folder_on(cfg!(windows), |name| std::env::var_os(name))
}

/// `data_folder` on Windows or not, with `var` reading the environment. A
/// variable set but empty counts as unset.
fn data_folder_on(windows: bool, var: impl Fn(&str) -> Option<OsString>) -> Option<PathBuf> {
    let var = |name| {
        var(name)
            .filter(|value| !value.is_empty())
            .map(PathBuf::from)
    };
    let base = var("XDG_STATE_HOME").or_else(|| {
        if windows {
            var("LOCALAPPDATA")
        } else {
            var("HOME").map(|home| home.join(".local/state"))
        }
    });
    base.map(|base| base.join("terra-sprites"))
}

/// The folder genomes are exported to and read from (design §6.7).
pub fn genome_folder() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join("genomes"))
}

/// The folder saves go in (design §6.7).
pub fn save_folder() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join("saves"))
}

/// The session log every session writes (design §2.7), in the game's
/// folder.
pub fn session_log() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join(SESSION_LOG))
}

/// The session log's name.
pub const SESSION_LOG: &str = "last_session.replay";

/// Where the default preset sits in a data folder.
pub const DEFAULT_PRESET: &str = "presets/default.ron";

/// What `--data <dir>` reads from its folder (design §6.7).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DataFolder {
    /// The data pack's files, as `(path within the pack, RON text)`: each
    /// the folder has in place of the built-in one, which stays for any it
    /// lacks.
    pub sources: Vec<(String, String)>,
    /// The folder's default preset, `presets/default.ron`, if it has one.
    pub preset: Option<String>,
}

/// Reads what `--data <dir>` gives (design §6.7). Fails naming a file the
/// folder has but can't be read, or the folder if it isn't one.
pub fn data_folder_files(dir: &Path) -> Result<DataFolder, String> {
    if !dir.is_dir() {
        return Err(format!("{} isn't a folder", dir.display()));
    }
    let read = |path: &str| -> Result<Option<String>, String> {
        let file = dir.join(path);
        // Something there that isn't a file, such as a folder or a broken
        // link, is a mistake to name, not a file to leave built in.
        if file.symlink_metadata().is_err() {
            return Ok(None);
        }
        if !file.is_file() {
            return Err(format!("{} isn't a file", file.display()));
        }
        std::fs::read_to_string(&file)
            .map(Some)
            .map_err(|err| format!("can't read {}: {err}", file.display()))
    };
    let mut sources = Vec::new();
    for &(path, builtin) in DataPack::builtin_sources() {
        let text = read(path)?.unwrap_or_else(|| builtin.to_string());
        sources.push((path.to_string(), text));
    }
    Ok(DataFolder {
        sources,
        preset: read(DEFAULT_PRESET)?,
    })
}

/// The settings' file, `settings.ron`, in the game's folder (design §6.7,
/// #307).
pub fn settings_file() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join(crate::settings::FILE))
}

/// Writes `bytes` as the file at `path`, making its folder if need be. It
/// writes a file beside it first, then puts that in place, so a file cut
/// short never leaves a broken one where a good one was (design §6.7).
pub fn write_in_place(path: &Path, bytes: &[u8]) -> std::io::Result<()> {
    if let Some(folder) = path.parent() {
        std::fs::create_dir_all(folder)?;
    }
    let mut partial = path.as_os_str().to_owned();
    partial.push(".partial");
    std::fs::write(&partial, bytes)?;
    std::fs::rename(&partial, path)
}

/// The folder the player's own themes are read from (design v34 §6.7).
pub fn theme_folder() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join("themes"))
}

/// The folder New world reads the player's own presets from (M2 design
/// §8.3).
pub fn preset_folder() -> Option<PathBuf> {
    data_folder().map(|folder| folder.join("presets"))
}

#[cfg(test)]
mod tests {
    use super::*;

    /// `data_folder_on(windows)` with only the variables `set`.
    fn on(windows: bool, set: &[(&str, &str)]) -> Option<PathBuf> {
        data_folder_on(windows, |name| {
            set.iter()
                .find(|&&(n, _)| n == name)
                .map(|&(_, value)| OsString::from(value))
        })
    }

    #[test]
    fn the_game_s_folder_is_in_the_state_folder() {
        let local = ("LOCALAPPDATA", "C:/Users/Player/AppData/Local");
        let home = ("HOME", "/home/player");
        let there = |folder: &str| Some(PathBuf::from(folder));
        assert_eq!(
            on(true, &[local, home]),
            there("C:/Users/Player/AppData/Local/terra-sprites")
        );
        assert_eq!(on(true, &[home]), None);
        assert_eq!(
            on(false, &[home]),
            there("/home/player/.local/state/terra-sprites")
        );
        for windows in [true, false] {
            assert_eq!(
                on(windows, &[("XDG_STATE_HOME", "/state"), local, home]),
                there("/state/terra-sprites")
            );
        }
        assert_eq!(
            on(false, &[("XDG_STATE_HOME", ""), home]),
            there("/home/player/.local/state/terra-sprites"),
            "set but empty counts as unset"
        );
        assert_eq!(on(false, &[]), None);
    }
}
